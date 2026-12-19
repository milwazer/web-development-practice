import re
from datetime import date

EMPTY = 'Заполните поле'


class RegistrationValidator:
    """Проверка данных формы регистрации. Возвращает словарь: поле -> текст ошибки."""

    def __init__(self, users):
        self.users = users

    def validate(self, form):
        errors = {}
        login = form.get('login', '').strip()
        password = form.get('password', '')
        full_name = form.get('full_name', '').strip()
        phone = form.get('phone', '').strip()
        email = form.get('email', '').strip()

        if not login:
            errors['login'] = EMPTY
        elif not re.fullmatch(r'[A-Za-z0-9]{6,50}', login):
            errors['login'] = 'Логин: только латиница и цифры, не меньше 6 символов'
        elif self.users.login_exists(login):
            errors['login'] = 'Такой логин уже занят'

        if not password:
            errors['password'] = EMPTY
        elif not 8 <= len(password) <= 100:
            errors['password'] = 'Пароль должен быть от 8 до 100 символов'

        if not full_name:
            errors['full_name'] = EMPTY
        elif not re.fullmatch(r'[А-Яа-яЁё ]{1,150}', full_name):
            errors['full_name'] = 'ФИО: только кириллица и пробелы'

        if not phone:
            errors['phone'] = EMPTY
        elif not re.fullmatch(r'8\(\d{3}\)\d{3}-\d{2}-\d{2}', phone):
            errors['phone'] = 'Телефон в формате 8(XXX)XXX-XX-XX'

        if not email:
            errors['email'] = EMPTY
        elif len(email) > 100 or not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+', email):
            errors['email'] = 'Неверный формат email'
        return errors


class ReviewValidator:
    """Проверка формы отзыва: текст и оценка от 1 до 5."""

    def validate(self, form):
        errors = {}
        text = form.get('review_text', '').strip()
        rating = form.get('review_rating', '')
        if not text:
            errors['review_text'] = EMPTY
        elif len(text) > 1000:
            errors['review_text'] = 'Отзыв не длиннее 1000 символов'
        if rating not in ['1', '2', '3', '4', '5']:
            errors['review_rating'] = 'Поставьте оценку от 1 до 5'
        return errors


class ApplicationValidator:
    """Проверка данных формы заявки."""

    PAYMENT_METHODS = ['Очное посещение', 'СБП']

    def __init__(self, rooms):
        self.rooms = rooms

    def validate(self, form):
        errors = {}
        room_id = form.get('room_id', '')
        start_date = form.get('start_date', '')
        payment = form.get('payment_method', '').strip()
        if not re.fullmatch(r'[0-9]{1,9}', room_id) or not self.rooms.get(int(room_id)):
            errors['room_id'] = 'Выберите помещение'
        try:
            if date.fromisoformat(start_date) < date.today():
                errors['start_date'] = 'Дата начала не может быть в прошлом'
        except ValueError:
            errors['start_date'] = 'Укажите дату начала'
        if payment not in self.PAYMENT_METHODS:
            errors['payment_method'] = 'Способ оплаты: «Очное посещение» или «СБП»'
        return errors
