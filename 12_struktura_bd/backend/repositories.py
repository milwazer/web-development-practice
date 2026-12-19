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
    STATUSES = ['Новая', 'Мероприятие назначено', 'Завершено']
    # статус меняется только по порядку: новая → назначено → завершено
    NEXT_STATUS = {'Новая': 'Мероприятие назначено', 'Мероприятие назначено': 'Завершено'}

    def __init__(self, db):
        self.db = db

    def create(self, user_id, room_id, start_date, payment_method):
        self.db.execute(
            'INSERT INTO applications (user_id, room_id, start_date, payment_method) VALUES (%s, %s, %s, %s)',
            (user_id, room_id, start_date, payment_method),
        )

    def get_by_user(self, user_id):
        return self.db.fetch_all(
            'SELECT a.*, r.name AS room_name, r.type AS room_type FROM applications a '
            'JOIN rooms r ON r.id = a.room_id WHERE a.user_id = %s ORDER BY a.created_at DESC, a.id DESC',
            (user_id,),
        )

    def get_all(self, status=None):
        """Все заявки; если передан статус — только заявки с этим статусом."""
        sql = ('SELECT a.*, r.name AS room_name, r.type AS room_type, u.full_name, u.phone FROM applications a '
               'JOIN rooms r ON r.id = a.room_id JOIN users u ON u.id = a.user_id')
        if status:
            return self.db.fetch_all(sql + ' WHERE a.status = %s ORDER BY a.created_at DESC, a.id DESC', (status,))
        return self.db.fetch_all(sql + ' ORDER BY a.created_at DESC, a.id DESC')

    def get(self, app_id):
        if app_id > 2147483647:  # больше максимального INT в MySQL — такой заявки быть не может
            return None
        return self.db.fetch_one('SELECT * FROM applications WHERE id = %s', (app_id,))

    def update(self, app_id, room_id, start_date, payment_method):
        self.db.execute('UPDATE applications SET room_id = %s, start_date = %s, payment_method = %s WHERE id = %s',
                        (room_id, start_date, payment_method, app_id))

    def delete(self, app_id):
        self.db.execute('DELETE FROM applications WHERE id = %s', (app_id,))

    def add_review(self, app_id, text, rating):
        self.db.execute('UPDATE applications SET review_text = %s, review_rating = %s WHERE id = %s',
                        (text, rating, app_id))

    def set_status(self, app_id, status):
        self.db.execute('UPDATE applications SET status = %s WHERE id = %s', (status, app_id))
