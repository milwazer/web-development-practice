import re
from datetime import date


class RegistrationValidator:
    """Проверка данных формы регистрации."""

    def __init__(self, users):
        self.users = users

    def validate(self, form):
        errors = []
        login = form.get('login', '').strip()
        password = form.get('password', '')
        full_name = form.get('full_name', '').strip()
        phone = form.get('phone', '').strip()
        email = form.get('email', '').strip()

        if not all([login, password, full_name, phone, email]):
            errors.append('Заполните все поля')
            return errors
        if not re.fullmatch(r'[A-Za-z0-9]{6,50}', login):
            errors.append('Логин: только латиница и цифры, не меньше 6 символов')
        elif self.users.login_exists(login):
            errors.append('Такой логин уже занят')
        if not 8 <= len(password) <= 100:
            errors.append('Пароль должен быть от 8 до 100 символов')
        if not re.fullmatch(r'[А-Яа-яЁё ]{1,150}', full_name):
            errors.append('ФИО: только кириллица и пробелы')
        if not re.fullmatch(r'8\(\d{3}\)\d{3}-\d{2}-\d{2}', phone):
            errors.append('Телефон в формате 8(XXX)XXX-XX-XX')
        if len(email) > 100 or not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+', email):
            errors.append('Неверный формат email')
        return errors


class ApplicationValidator:
    """Проверка данных формы заявки."""

    PAYMENT_METHODS = ['Очное посещение', 'СБП']

    def __init__(self, rooms):
        self.rooms = rooms

    def validate(self, form):
        errors = []
        room_id = form.get('room_id', '')
        start_date = form.get('start_date', '')
        payment = form.get('payment_method', '').strip()
        if not re.fullmatch(r'[0-9]{1,9}', room_id) or not self.rooms.get(int(room_id)):
            errors.append('Выберите помещение')
        try:
            if date.fromisoformat(start_date) < date.today():
                errors.append('Дата начала не может быть в прошлом')
        except ValueError:
            errors.append('Укажите дату начала')
        if payment not in self.PAYMENT_METHODS:
            errors.append('Способ оплаты: «Очное посещение» или «СБП»')
        return errors
