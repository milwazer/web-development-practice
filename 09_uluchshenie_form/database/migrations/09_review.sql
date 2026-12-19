-- Миграция для уже созданной базы (работа № 9): поля для отзыва в заявке.
-- Запуск: docker compose exec -T db mysql -uconf -pconf conferences < database/migrations/09_review.sql
SET NAMES utf8mb4;

ALTER TABLE applications
    ADD COLUMN review_text TEXT NULL,
    ADD COLUMN review_rating TINYINT NULL CHECK (review_rating BETWEEN 1 AND 5);
