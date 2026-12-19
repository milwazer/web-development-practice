from werkzeug.security import generate_password_hash, check_password_hash


class UserRepository:
    def __init__(self, db):
        self.db = db

    def login_exists(self, login):
        return self.db.fetch_one('SELECT id FROM users WHERE login = %s', (login,)) is not None

    def create(self, login, password, full_name, email, phone):
        self.db.execute(
            'INSERT INTO users (login, password_hash, full_name, email, phone) VALUES (%s, %s, %s, %s, %s)',
            (login, generate_password_hash(password), full_name, email, phone),
        )

    def check_login(self, login, password):
        user = self.db.fetch_one('SELECT * FROM users WHERE login = %s', (login,))
        if user and check_password_hash(user['password_hash'], password):
            return user
        return None

    def get(self, user_id):
        return self.db.fetch_one('SELECT login, full_name, phone, email FROM users WHERE id = %s', (user_id,))


class RoomRepository:
    def __init__(self, db):
        self.db = db

    def get_all(self):
        return self.db.fetch_all('SELECT * FROM rooms ORDER BY name')

    def get(self, room_id):
        return self.db.fetch_one('SELECT * FROM rooms WHERE id = %s', (room_id,))


class ApplicationRepository:
    # статус и отзыв лежат в отдельных таблицах, в запросах они подтягиваются под старыми именами полей
    SELECT = ('SELECT a.*, s.name AS status, rv.rating AS review_rating, rv.text AS review_text, '
              'r.name AS room_name, r.type AS room_type, u.full_name, u.phone FROM applications a '
              'JOIN statuses s ON s.id = a.status_id JOIN rooms r ON r.id = a.room_id '
              'JOIN users u ON u.id = a.user_id LEFT JOIN reviews rv ON rv.application_id = a.id ')
    ORDER = ' ORDER BY a.created_at DESC, a.id DESC'

    def __init__(self, db):
        self.db = db

    def statuses(self):
        """Список статусов из справочника по порядку id."""
        return [row['name'] for row in self.db.fetch_all('SELECT name FROM statuses ORDER BY id')]

    def next_status(self):
        """Статус меняется только по порядку: новая → назначено → завершено."""
        names = self.statuses()
        return dict(zip(names, names[1:]))

    def create(self, user_id, room_id, start_date, payment_method):
        self.db.execute(
            'INSERT INTO applications (user_id, room_id, start_date, payment_method) VALUES (%s, %s, %s, %s)',
            (user_id, room_id, start_date, payment_method),
        )

    def get_by_user(self, user_id):
        return self.db.fetch_all(self.SELECT + 'WHERE a.user_id = %s' + self.ORDER, (user_id,))

    def get_all(self, status=None):
        """Все заявки; если передан статус — только заявки с этим статусом."""
        if status:
            return self.db.fetch_all(self.SELECT + 'WHERE s.name = %s' + self.ORDER, (status,))
        return self.db.fetch_all(self.SELECT + self.ORDER)

    def get(self, app_id):
        if app_id > 2147483647:  # больше максимального INT в MySQL — такой заявки быть не может
            return None
        return self.db.fetch_one(self.SELECT + 'WHERE a.id = %s', (app_id,))

    def update(self, app_id, room_id, start_date, payment_method):
        self.db.execute('UPDATE applications SET room_id = %s, start_date = %s, payment_method = %s WHERE id = %s',
                        (room_id, start_date, payment_method, app_id))

    def delete(self, app_id):
        self.db.execute('DELETE FROM applications WHERE id = %s', (app_id,))

    def add_review(self, app_id, text, rating):
        self.db.execute('INSERT INTO reviews (application_id, rating, text) VALUES (%s, %s, %s)',
                        (app_id, rating, text))

    def set_status(self, app_id, status):
        self.db.execute('UPDATE applications SET status_id = (SELECT id FROM statuses WHERE name = %s) WHERE id = %s',
                        (status, app_id))
