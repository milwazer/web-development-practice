-- Проверка целостности связей. В каждом запросе, кроме последнего, должно получиться 0.
-- Запуск: docker compose exec -T db mysql -uconf -pconf conferences < database/checks/check_integrity.sql
SET NAMES utf8mb4;

SELECT 'Заявки без пользователя' AS проверка, COUNT(*) AS ошибок
FROM applications a LEFT JOIN users u ON u.id = a.user_id WHERE u.id IS NULL
UNION ALL
SELECT 'Заявки без зала', COUNT(*)
FROM applications a LEFT JOIN rooms r ON r.id = a.room_id WHERE r.id IS NULL
UNION ALL
SELECT 'Заявки без статуса', COUNT(*)
FROM applications a LEFT JOIN statuses s ON s.id = a.status_id WHERE s.id IS NULL
UNION ALL
SELECT 'Отзывы без заявки', COUNT(*)
FROM reviews rv LEFT JOIN applications a ON a.id = rv.application_id WHERE a.id IS NULL
UNION ALL
SELECT 'Отзывы у незавершённых заявок', COUNT(*)
FROM reviews rv JOIN applications a ON a.id = rv.application_id
JOIN statuses s ON s.id = a.status_id WHERE s.name <> 'Завершено';

-- Внешние ключи базы
SELECT TABLE_NAME AS таблица, COLUMN_NAME AS поле, REFERENCED_TABLE_NAME AS ссылается_на
FROM information_schema.KEY_COLUMN_USAGE
WHERE TABLE_SCHEMA = 'conferences' AND REFERENCED_TABLE_NAME IS NOT NULL
ORDER BY TABLE_NAME, COLUMN_NAME;
