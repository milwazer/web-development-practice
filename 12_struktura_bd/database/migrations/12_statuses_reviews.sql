-- Миграция базы из работы № 11: статусы и отзывы выносятся в отдельные таблицы.
-- Данные не теряются: статус заявки становится ссылкой на справочник, отзывы переносятся в reviews.
-- Запуск в папке 11_veb_prilozhenie: docker compose exec -T db mysql -uconf -pconf conferences < ../12_struktura_bd/database/migrations/12_statuses_reviews.sql
SET NAMES utf8mb4;

-- 1. Справочник статусов
CREATE TABLE statuses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

INSERT INTO statuses (id, name) VALUES
(1, 'Новая'),
(2, 'Мероприятие назначено'),
(3, 'Завершено');

-- 2. Статус заявки: текст → ссылка на справочник
-- (если у заявки статус не из справочника, следующий ALTER остановится с ошибкой – такую заявку нужно исправить вручную)
ALTER TABLE applications ADD COLUMN status_id INT NULL AFTER start_date;

UPDATE applications a JOIN statuses s ON s.name = a.status SET a.status_id = s.id;

ALTER TABLE applications
    MODIFY status_id INT NOT NULL DEFAULT 1,
    ADD FOREIGN KEY (status_id) REFERENCES statuses(id);

-- 3. Таблица отзывов и перенос в неё старых отзывов
CREATE TABLE reviews (
    id INT AUTO_INCREMENT PRIMARY KEY,
    application_id INT NOT NULL UNIQUE,
    rating TINYINT NOT NULL CHECK (rating BETWEEN 1 AND 5),
    text TEXT NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (application_id) REFERENCES applications(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

INSERT INTO reviews (application_id, rating, text)
SELECT id, review_rating, review_text FROM applications WHERE review_text IS NOT NULL;

-- 4. Старые поля больше не нужны
ALTER TABLE applications
    DROP COLUMN status,
    DROP COLUMN review_text,
    DROP COLUMN review_rating;
