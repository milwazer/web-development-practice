import os
from datetime import date

import mysql.connector
from flask import Flask, render_template, request, redirect, url_for, session, flash
from mysql.connector import errorcode

from config import Config
from database import Database
from repositories import UserRepository, RoomRepository, ApplicationRepository
from validators import RegistrationValidator, ApplicationValidator, ReviewValidator, EMPTY
from security import login_required, role_required, get_csrf_token, check_csrf

app = Flask(__name__, template_folder='../frontend/templates', static_folder='../frontend/static')
app.config.from_object(Config)
app.jinja_env.globals['csrf_token'] = get_csrf_token

db = Database(Config)
users = UserRepository(db)
rooms = RoomRepository(db)
applications = ApplicationRepository(db)


@app.before_request
def before_request():
    check_csrf()


@app.errorhandler(400)
def bad_request(e):
    return render_template('error.html', code=400, text='Неверный запрос. Обновите страницу и попробуйте ещё раз.'), 400


@app.errorhandler(403)
def forbidden(e):
    return render_template('error.html', code=403, text='Доступ запрещён.'), 403


@app.errorhandler(404)
def not_found(e):
    return render_template('error.html', code=404, text='Страница не найдена.'), 404


@app.errorhandler(405)
def not_allowed(e):
    return render_template('error.html', code=405, text='Так открыть эту страницу нельзя.'), 405


@app.errorhandler(mysql.connector.Error)
def database_error(e):
    # Ошибку пишем в журнал сервера, а пользователю показываем понятную страницу
    app.logger.error('Ошибка БД: %s', e)
    if e.errno == errorcode.CR_CONN_HOST_ERROR:
        return render_template('error.html', code=503,
                               text='База данных временно недоступна. Попробуйте позже.'), 503
    return render_template('error.html', code=500, text='Ошибка при работе с базой данных.'), 500


@app.route('/')
def index():
    return render_template('index.html', rooms=rooms.get_all())


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        errors = RegistrationValidator(users).validate(request.form)
        if errors:
            return render_template('register.html', form=request.form, errors=errors)
        f = request.form
        try:
            users.create(f['login'].strip(), f['password'], f['full_name'].strip(),
                         f['email'].strip(), f['phone'].strip())
        except mysql.connector.IntegrityError as e:
            # 1062 — такой логин успели занять между проверкой и записью
            if e.errno != errorcode.ER_DUP_ENTRY:
                raise
            return render_template('register.html', form=request.form, errors={'login': 'Такой логин уже занят'})
        flash('Регистрация прошла успешно, войдите в систему', 'success')
        return redirect(url_for('login'))
    return render_template('register.html', form={}, errors={})


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        errors = {}
        if not request.form.get('login', '').strip():
            errors['login'] = EMPTY
        if not request.form.get('password', ''):
            errors['password'] = EMPTY
        if errors:
            return render_template('login.html', form=request.form, errors=errors)
        user = users.check_login(request.form.get('login', '').strip(), request.form.get('password', ''))
        if not user:
            # общая ошибка над формой: не говорим, что именно неверно — логин или пароль
            return render_template('login.html', form=request.form, errors={'form': 'Неверный логин или пароль'})
        session.clear()  # новая сессия после входа
        session.permanent = True
        session['user_id'] = user['id']
        session['full_name'] = user['full_name']
        session['role'] = user['role']
        return redirect(url_for('admin' if user['role'] == 'admin' else 'my_applications'))
    return render_template('login.html', form={}, errors={})


@app.route('/logout', methods=['POST'])
@login_required
def logout():
    session.clear()
    return redirect(url_for('index'))


@app.route('/applications')
@role_required('user')
def my_applications():
    return render_template('applications.html', items=applications.get_by_user(session['user_id']),
                           review_for=None, errors={}, form={})


@app.route('/profile')
@role_required('user')
def profile():
    items = applications.get_by_user(session['user_id'])
    counts = {s: 0 for s in applications.statuses()}
    for a in items:
        counts[a['status']] += 1
    return render_template('profile.html', user=users.get(session['user_id']), total=len(items), counts=counts)


@app.route('/applications/<int:app_id>/review', methods=['POST'])
@role_required('user')
def add_review(app_id):
    a = applications.get(app_id)
    if not a or a['user_id'] != session['user_id']:
        flash('Заявка не найдена', 'error')
    elif a['status'] != 'Завершено':
        flash('Отзыв можно оставить только после завершения мероприятия', 'error')
    elif a['review_text']:
        flash('Отзыв к этой заявке уже оставлен', 'error')
    else:
        errors = ReviewValidator().validate(request.form)
        if errors:
            # показываем ошибки прямо в форме отзыва этой заявки
            return render_template('applications.html', items=applications.get_by_user(session['user_id']),
                                   review_for=app_id, errors=errors, form=request.form)
        applications.add_review(app_id, request.form['review_text'].strip(), int(request.form['review_rating']))
        flash('Спасибо за отзыв!', 'success')
    return redirect(url_for('my_applications'))


@app.route('/applications/new', methods=['GET', 'POST'])
@role_required('user')
def new_application():
    if request.method == 'POST':
        errors = ApplicationValidator(rooms).validate(request.form)
        if errors:
            return render_template('new_application.html', rooms=rooms.get_all(), form=request.form,
                                   errors=errors, today=date.today(), payment_methods=ApplicationValidator.PAYMENT_METHODS)
        f = request.form
        applications.create(session['user_id'], int(f['room_id']), f['start_date'], f['payment_method'].strip())
        flash('Заявка отправлена', 'success')
        return redirect(url_for('my_applications'))
    return render_template('new_application.html', rooms=rooms.get_all(), form={}, errors={}, today=date.today(),
                           payment_methods=ApplicationValidator.PAYMENT_METHODS)


def get_new_application(app_id):
    """Заявка текущего пользователя, которую ещё можно изменить или удалить (статус «Новая»)."""
    a = applications.get(app_id)
    if not a or a['user_id'] != session['user_id']:
        flash('Заявка не найдена', 'error')
        return None
    if a['status'] != 'Новая':
        flash('Изменить или удалить можно только новую заявку', 'error')
        return None
    return a


@app.route('/applications/<int:app_id>/edit', methods=['GET', 'POST'])
@role_required('user')
def edit_application(app_id):
    a = get_new_application(app_id)
    if not a:
        return redirect(url_for('my_applications'))
    if request.method == 'POST':
        errors = ApplicationValidator(rooms).validate(request.form)
        if errors:
            return render_template('new_application.html', rooms=rooms.get_all(), form=request.form, errors=errors,
                                   today=date.today(), payment_methods=ApplicationValidator.PAYMENT_METHODS, edit=True)
        f = request.form
        applications.update(app_id, int(f['room_id']), f['start_date'], f['payment_method'].strip())
        flash('Заявка изменена', 'success')
        return redirect(url_for('my_applications'))
    form = {'room_id': str(a['room_id']), 'start_date': a['start_date'].isoformat(),
            'payment_method': a['payment_method']}
    return render_template('new_application.html', rooms=rooms.get_all(), form=form, errors={}, today=date.today(),
                           payment_methods=ApplicationValidator.PAYMENT_METHODS, edit=True)


@app.route('/applications/<int:app_id>/delete', methods=['POST'])
@role_required('user')
def delete_application(app_id):
    if get_new_application(app_id):
        applications.delete(app_id)
        flash('Заявка удалена', 'success')
    return redirect(url_for('my_applications'))


@app.route('/admin')
@role_required('admin')
def admin():
    status = request.args.get('status', '')
    if status not in applications.statuses():
        status = ''  # неизвестный статус — показываем все заявки
    return render_template('admin.html', items=applications.get_all(status), statuses=applications.statuses(),
                           current=status, next_status=applications.next_status())


@app.route('/admin/status/<int:app_id>', methods=['POST'])
@role_required('admin')
def change_status(app_id):
    a = applications.get(app_id)
    if not a:
        flash('Заявка не найдена', 'error')
    elif request.form.get('status') != applications.next_status().get(a['status']):
        # пропустить статус или вернуть назад нельзя
        flash('Статус меняется только по порядку: новая → назначено → завершено', 'error')
    else:
        applications.set_status(app_id, request.form['status'])
        flash('Статус заявки изменён на «%s»' % request.form['status'], 'success')
    return redirect(url_for('admin'))


if __name__ == '__main__':
    app.run(debug=os.environ.get('FLASK_DEBUG') == '1')
