import mysql.connector


class Database:
    """Подключение к MySQL и выполнение запросов.

    Все запросы выполняются как подготовленные выражения (prepared statements):
    сначала MySQL получает текст запроса с метками %s, затем отдельно — значения.
    Поэтому данные пользователя не могут изменить сам запрос (защита от SQL-инъекций).
    """

    def __init__(self, config):
        self.config = config

    def connect(self):
        return mysql.connector.connect(
            host=self.config.DB_HOST,
            port=self.config.DB_PORT,
            user=self.config.DB_USER,
            password=self.config.DB_PASSWORD,
            database=self.config.DB_NAME,
            charset='utf8mb4',
        )

    def _run(self, sql, params, fetch):
        conn = self.connect()
        try:
            cur = conn.cursor(prepared=True, dictionary=True)
            cur.execute(sql, params)
            if fetch == 'all':
                result = cur.fetchall()
            elif fetch == 'one':
                result = cur.fetchone()
            else:
                conn.commit()
                result = None
            cur.close()
            return result
        finally:
            conn.close()

    def fetch_all(self, sql, params=()):
        return self._run(sql, params, 'all')

    def fetch_one(self, sql, params=()):
        return self._run(sql, params, 'one')

    def execute(self, sql, params=()):
        self._run(sql, params, None)
