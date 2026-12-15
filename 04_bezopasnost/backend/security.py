import secrets
from functools import wraps

from flask import session, redirect, url_for, request, abort


def login_required(view):
    """Страница только для вошедших пользователей."""
    @wraps(view)
    def wrapper(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return view(*args, **kwargs)
    return wrapper


def role_required(role):
    """Страница только для пользователей с нужной ролью (user или admin)."""
    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            if 'user_id' not in session:
                return redirect(url_for('login'))
            if session.get('role') != role:
                abort(403)
            return view(*args, **kwargs)
        return wrapper
    return decorator


def get_csrf_token():
    """CSRF-токен хранится в сессии и вставляется скрытым полем в каждую форму."""
    if 'csrf_token' not in session:
        session['csrf_token'] = secrets.token_hex(32)
    return session['csrf_token']


def check_csrf():
    """Для всех POST-запросов проверяем, что токен из формы совпадает с токеном в сессии."""
    if request.method == 'POST':
        token = request.form.get('csrf_token', '')
        if not token or not secrets.compare_digest(token, session.get('csrf_token', '')):
            abort(400)
