import os
import secrets
from datetime import timedelta


class Config:
    # Секретный ключ берётся из переменной окружения, иначе создаётся случайный при запуске
    SECRET_KEY = os.environ.get('SECRET_KEY') or secrets.token_hex(32)

    # Защита cookie сессии
    SESSION_COOKIE_HTTPONLY = True   # cookie недоступна из JavaScript
    SESSION_COOKIE_SAMESITE = 'Lax'  # cookie не отправляется с чужих сайтов
    SESSION_COOKIE_SECURE = os.environ.get('COOKIE_SECURE') == '1'  # только по HTTPS (включается на сервере)
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=30)  # сессия живёт 30 минут

    DB_HOST = os.environ.get('DB_HOST', '127.0.0.1')
    DB_PORT = int(os.environ.get('DB_PORT', 3307))
    DB_USER = os.environ.get('DB_USER', 'conf')
    DB_PASSWORD = os.environ.get('DB_PASSWORD', 'conf')
    DB_NAME = os.environ.get('DB_NAME', 'conferences')
