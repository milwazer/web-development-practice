-- Начальные данные
SET NAMES utf8mb4;

-- Администратор: логин Conf2027, пароль Demo77 (хранится хеш)
INSERT INTO users (login, password_hash, full_name, email, phone, role) VALUES
('Conf2027', 'scrypt:32768:8:1$jOOIiYWvokQTUGXf$b8b5cc7165cf360633688c8ad9e551bcbbe2dd05f05c09fd7dfe1c596e2290541e726eacd06bf4c2c487911d96d5bc77e43f64f2f75755ea7f836096744bd203',
 'Администратор', 'admin@conf.ru', '8(900)000-00-00', 'admin');

INSERT INTO rooms (name, type) VALUES
('Аудитория 101', 'аудитория'),
('Аудитория 205', 'аудитория'),
('Коворкинг «Старт»', 'коворкинг'),
('Кинозал', 'кинозал');

INSERT INTO statuses (id, name) VALUES
(1, 'Новая'),
(2, 'Мероприятие назначено'),
(3, 'Завершено');
