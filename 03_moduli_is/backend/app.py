from flask import Flask, render_template, request, redirect, url_for, session, flash

from config import Config
from database import Database
from repositories import UserRepository, RoomRepository, ApplicationRepository
from validators import RegistrationValidator, ApplicationValidator

app = Flask(__name__, template_folder='../frontend/templates', static_folder='../frontend/static')
app.config.from_object(Config)

db = Database(Config)
users = UserRepository(db)
rooms = RoomRepository(db)
applications = ApplicationRepository(db)


@app.route('/')
def index():
    return render_template('index.html', rooms=rooms.get_all())


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        errors = RegistrationValidator(users).validate(request.form)
        if errors:
            for e in errors:
                flash(e, 'error')
            return render_template('register.html', form=request.form)
        f = request.form
        users.create(f['login'].strip(), f['password'], f['full_name'].strip(), f['email'].strip(), f['phone'].strip())
        flash('Регистрация прошла успешно, войдите в систему', 'success')
        return redirect(url_for('login'))
    return render_template('register.html', form={})


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = users.check_login(request.form.get('login', '').strip(), request.form.get('password', ''))
        if not user:
            flash('Неверный логин или пароль', 'error')
            return render_template('login.html', form=request.form)
        session['user_id'] = user['id']
        session['full_name'] = user['full_name']
        session['role'] = user['role']
        return redirect(url_for('admin' if user['role'] == 'admin' else 'my_applications'))
    return render_template('login.html', form={})


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))


@app.route('/applications')
def my_applications():
    if session.get('role') == 'admin':
        return redirect(url_for('admin'))
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('applications.html', items=applications.get_by_user(session['user_id']))


@app.route('/applications/new', methods=['GET', 'POST'])
def new_application():
    if session.get('role') == 'admin':
        return redirect(url_for('admin'))
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if request.method == 'POST':
        errors = ApplicationValidator(rooms).validate(request.form)
        if errors:
            for e in errors:
                flash(e, 'error')
            return render_template('new_application.html', rooms=rooms.get_all(), form=request.form)
        f = request.form
        applications.create(session['user_id'], int(f['room_id']), f['start_date'], f['payment_method'].strip())
        flash('Заявка отправлена', 'success')
        return redirect(url_for('my_applications'))
    return render_template('new_application.html', rooms=rooms.get_all(), form={})


@app.route('/admin')
def admin():
    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    return render_template('admin.html', items=applications.get_all(), statuses=applications.STATUSES)


@app.route('/admin/status/<int:app_id>', methods=['POST'])
def change_status(app_id):
    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    status = request.form.get('status')
    if status in applications.STATUSES:
        applications.set_status(app_id, status)
        flash('Статус заявки изменён', 'success')
    return redirect(url_for('admin'))


if __name__ == '__main__':
    app.run(debug=True)
