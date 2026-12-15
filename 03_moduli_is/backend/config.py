import os


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key')
    DB_HOST = os.environ.get('DB_HOST', '127.0.0.1')
    DB_PORT = int(os.environ.get('DB_PORT', 3307))
    DB_USER = os.environ.get('DB_USER', 'conf')
    DB_PASSWORD = os.environ.get('DB_PASSWORD', 'conf')
    DB_NAME = os.environ.get('DB_NAME', 'conferences')
