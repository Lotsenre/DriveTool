-- ToolDrive Database Schema
-- PostgreSQL 16 | 3НФ

-- ============================================================
-- СПРАВОЧНИКИ
-- ============================================================

CREATE TABLE roles (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE equipment_statuses (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE rental_statuses (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE categories (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE
);

-- ============================================================
-- ПОЛЬЗОВАТЕЛИ
-- ============================================================

CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    login VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(200) NOT NULL,
    role_id INT NOT NULL REFERENCES roles(id),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    last_login_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

-- ============================================================
-- КЛИЕНТЫ
-- ============================================================

CREATE TABLE clients (
    id SERIAL PRIMARY KEY,
    full_name VARCHAR(200) NOT NULL,
    phone VARCHAR(20),
    email VARCHAR(150),
    passport_data VARCHAR(100),
    client_type VARCHAR(20) NOT NULL DEFAULT 'physical' CHECK (client_type IN ('physical', 'legal')),
    company_name VARCHAR(200),
    created_at TIMESTAMP DEFAULT NOW()
);

-- ============================================================
-- ТЕХНИКА И ОБОРУДОВАНИЕ
-- ============================================================

CREATE TABLE equipment (
    id SERIAL PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    category_id INT NOT NULL REFERENCES categories(id),
    description TEXT,
    daily_rate NUMERIC(10, 2) NOT NULL CHECK (daily_rate > 0),
    status_id INT NOT NULL REFERENCES equipment_statuses(id),
    created_at TIMESTAMP DEFAULT NOW()
);

-- ============================================================
-- АРЕНДА
-- ============================================================

CREATE TABLE rentals (
    id SERIAL PRIMARY KEY,
    client_id INT NOT NULL REFERENCES clients(id),
    equipment_id INT NOT NULL REFERENCES equipment(id),
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    total_cost NUMERIC(12, 2) NOT NULL CHECK (total_cost >= 0),
    status_id INT NOT NULL REFERENCES rental_statuses(id),
    created_by INT REFERENCES users(id),
    created_at TIMESTAMP DEFAULT NOW(),
    CONSTRAINT valid_dates CHECK (end_date >= start_date)
);

-- ============================================================
-- ИНДЕКСЫ
-- ============================================================

CREATE INDEX idx_rentals_client ON rentals(client_id);
CREATE INDEX idx_rentals_equipment ON rentals(equipment_id);
CREATE INDEX idx_rentals_status ON rentals(status_id);
CREATE INDEX idx_rentals_dates ON rentals(start_date, end_date);
CREATE INDEX idx_equipment_category ON equipment(category_id);
CREATE INDEX idx_equipment_status ON equipment(status_id);

-- ============================================================
-- ТЕСТОВЫЕ ДАННЫЕ
-- ============================================================

-- Роли
INSERT INTO roles (name) VALUES
    ('Admin'),
    ('Manager'),
    ('Operator');

-- Статусы техники
INSERT INTO equipment_statuses (name) VALUES
    ('Доступна'),
    ('В аренде'),
    ('На обслуживании');

-- Статусы аренды
INSERT INTO rental_statuses (name) VALUES
    ('Активна'),
    ('Завершена'),
    ('Отменена');

-- Категории техники
INSERT INTO categories (name) VALUES
    ('Землеройная техника'),
    ('Подъёмное оборудование'),
    ('Дорожная техника'),
    ('Электроинструмент'),
    ('Сварочное оборудование'),
    ('Компрессоры и пневматика');

-- Пользователи (пароли: Admin123!, Manager123!, Operator123!)
-- Хеши BCrypt (cost=11)
INSERT INTO users (login, password_hash, full_name, role_id) VALUES
    ('admin', '$2a$11$cmBMp2OvNV7oZY/Az1v7MO3XS9TZPrA5ENbB/lG8HqMuwNm0D9lIK', 'Иванов Алексей Петрович', 1),
    ('manager1', '$2a$11$8uQyVNeMToxHW0TF517Gh.wLM7a3cRAN9EVb4g6M1k6oqB6WZYQti', 'Смирнова Елена Владимировна', 2),
    ('manager2', '$2a$11$8uQyVNeMToxHW0TF517Gh.wLM7a3cRAN9EVb4g6M1k6oqB6WZYQti', 'Козлов Дмитрий Сергеевич', 2),
    ('operator1', '$2a$11$rclrMuY9bsY0qgDJBwVa..2BZX/vHLSqGaWeVV5an3UMd/vhL6S32', 'Новикова Анна Михайловна', 3);

-- Клиенты
INSERT INTO clients (full_name, phone, email, passport_data, client_type, company_name) VALUES
    ('Петров Михаил Иванович', '+7-916-234-56-78', 'petrov@mail.ru', '4510 123456', 'physical', NULL),
    ('Соколов Андрей Николаевич', '+7-903-345-67-89', 'sokolov@gmail.com', '4511 234567', 'physical', NULL),
    ('Васильева Ольга Дмитриевна', '+7-926-456-78-90', 'vasilyeva@yandex.ru', '4512 345678', 'physical', NULL),
    ('ООО СтройМонтаж', '+7-495-678-90-12', 'info@stroymont.ru', NULL, 'legal', 'ООО СтройМонтаж'),
    ('ИП Фёдоров Виктор Александрович', '+7-912-567-89-01', 'fedorov@bk.ru', '4513 456789', 'legal', 'ИП Фёдоров В.А.'),
    ('АО РемСтрой', '+7-499-789-01-23', 'office@remstroy.ru', NULL, 'legal', 'АО РемСтрой'),
    ('Морозов Игорь Сергеевич', '+7-985-678-90-12', 'morozov@mail.ru', '4514 567890', 'physical', NULL),
    ('Кузнецова Наталья Павловна', '+7-967-789-01-23', 'kuznetsova@gmail.com', '4515 678901', 'physical', NULL);

-- Техника
INSERT INTO equipment (name, category_id, description, daily_rate, status_id) VALUES
    ('Экскаватор CAT 320', 1, 'Гусеничный экскаватор, ковш 1.2 м³, глубина копания 6.7 м', 18000.00, 1),
    ('Мини-экскаватор Komatsu PC55', 1, 'Компактный экскаватор для ограниченного пространства, масса 5.5 т', 7500.00, 2),
    ('Бульдозер Komatsu D65', 1, 'Бульдозер мощностью 180 л.с., отвал 3.9 м', 15000.00, 1),
    ('Автокран XCMG 25т', 2, 'Автокран грузоподъёмностью 25 тонн, вылет стрелы 31 м', 22000.00, 1),
    ('Телескопический погрузчик Manitou', 2, 'Грузоподъёмность 3.5 т, высота подъёма 7 м', 9000.00, 1),
    ('Вилочный погрузчик Toyota 2.5т', 2, 'Электрический погрузчик для закрытых помещений', 4500.00, 3),
    ('Асфальтоукладчик Vogele 1800', 3, 'Ширина укладки до 9 м, производительность 500 т/ч', 35000.00, 1),
    ('Каток дорожный HAMM 10т', 3, 'Вибрационный каток, ширина вальца 1.68 м', 12000.00, 2),
    ('Перфоратор Hilti TE 70', 4, 'Мощность 1400 Вт, энергия удара 10.5 Дж, SDS-max', 800.00, 1),
    ('Отбойный молоток Bosch GSH 11 E', 4, 'Мощность 1500 Вт, энергия удара 23 Дж', 600.00, 1),
    ('Сварочный аппарат Lincoln Electric 350', 5, 'Инверторный, ток 350А, MIG/MAG/TIG/MMA', 1500.00, 1),
    ('Сварочный полуавтомат ESAB Rebel 215', 5, 'Многопроцессорный, ток 215А, вес 9.5 кг', 1200.00, 1),
    ('Компрессор Atlas Copco 5м³/мин', 6, 'Дизельный, производительность 5 м³/мин, давление 7 бар', 5500.00, 1),
    ('Отбойный молоток пневматический МО-2Б', 6, 'Энергия удара 50 Дж, расход воздуха 0.9 м³/мин', 700.00, 1);

-- Аренды (исторические и активные)
INSERT INTO rentals (client_id, equipment_id, start_date, end_date, total_cost, status_id, created_by) VALUES
    -- Завершённые
    (1, 9, '2025-01-05', '2025-01-07', 2400.00, 2, 2),
    (4, 1, '2025-01-10', '2025-01-20', 180000.00, 2, 2),
    (2, 11, '2025-01-15', '2025-01-17', 3000.00, 2, 3),
    (5, 4, '2025-01-20', '2025-01-25', 110000.00, 2, 2),
    (6, 7, '2025-02-01', '2025-02-10', 315000.00, 2, 2),
    (3, 13, '2025-02-05', '2025-02-08', 16500.00, 2, 3),
    (1, 12, '2025-02-10', '2025-02-12', 2400.00, 2, 2),
    (4, 3, '2025-02-15', '2025-02-22', 105000.00, 2, 2),
    (7, 10, '2025-03-01', '2025-03-03', 1800.00, 2, 3),
    (8, 14, '2025-03-05', '2025-03-07', 2100.00, 2, 2),
    -- Отменённые
    (2, 5, '2025-03-10', '2025-03-15', 45000.00, 3, 2),
    (6, 6, '2025-03-12', '2025-03-14', 9000.00, 3, 3),
    -- Активные (даты актуальны на момент разработки)
    (4, 2, CURRENT_DATE - 3, CURRENT_DATE + 4, 52500.00, 1, 2),
    (5, 8, CURRENT_DATE - 1, CURRENT_DATE + 6, 84000.00, 1, 2),
    (6, 1, CURRENT_DATE, CURRENT_DATE + 9, 162000.00, 1, 2);

-- ============================================================
-- ПОЛЕЗНЫЕ ЗАПРОСЫ ДЛЯ ПРОВЕРКИ
-- ============================================================

-- Проверить все таблицы
-- SELECT table_name FROM information_schema.tables WHERE table_schema = 'public';

-- Активные аренды с деталями
-- SELECT r.id, c.full_name, e.name, r.start_date, r.end_date, r.total_cost, rs.name AS status
-- FROM rentals r
-- JOIN clients c ON c.id = r.client_id
-- JOIN equipment e ON e.id = r.equipment_id
-- JOIN rental_statuses rs ON rs.id = r.status_id
-- WHERE rs.name = 'Активна';

-- Выручка по месяцам
-- SELECT DATE_TRUNC('month', end_date) AS month, SUM(total_cost) AS revenue
-- FROM rentals WHERE status_id = 2
-- GROUP BY month ORDER BY month;

-- Загруженность техники
-- SELECT e.name, COUNT(r.id) AS rental_count, SUM(r.end_date - r.start_date) AS total_days
-- FROM equipment e
-- LEFT JOIN rentals r ON r.equipment_id = e.id AND r.status_id = 2
-- GROUP BY e.id, e.name
-- ORDER BY total_days DESC NULLS LAST;

-- ============================================================
-- ЗАПРОСЫ ДЛЯ УПРАВЛЕНИЯ ПОЛЬЗОВАТЕЛЯМИ
-- ============================================================
-- ДОСТУП: весь раздел только Admin
-- Исключение: смена своего пароля доступна всем ролям

-- [Система — вызывается при каждом входе, без проверки роли]
-- Авторизация: получить пользователя по логину для проверки пароля
-- SELECT u.id, u.login, u.password_hash, u.full_name, u.is_active, r.name AS role
-- FROM users u
-- JOIN roles r ON r.id = u.role_id
-- WHERE u.login = $1;

-- [Система — вызывается сразу после успешного входа]
-- Обновить время последнего входа
-- UPDATE users SET last_login_at = NOW() WHERE id = $1;

-- [Роль: Admin]
-- Список пользователей для страницы управления
-- SELECT u.id, u.login, u.full_name, r.name AS role, u.is_active, u.last_login_at
-- FROM users u
-- JOIN roles r ON r.id = u.role_id
-- ORDER BY u.created_at DESC;

-- [Роль: Admin]
-- Создать нового пользователя (вызывать из C# с BCrypt-хешем пароля)
-- INSERT INTO users (login, password_hash, full_name, role_id, is_active)
-- VALUES ($1, $2, $3, $4, TRUE)
-- RETURNING id, login, full_name, role_id, is_active, created_at;

-- [Роль: Admin]
-- Заблокировать / разблокировать пользователя
-- UPDATE users SET is_active = $1 WHERE id = $2;

-- [Роль: Admin]
-- Изменить роль пользователя
-- UPDATE users SET role_id = (SELECT id FROM roles WHERE name = $1) WHERE id = $2;

-- [Роль: Admin, Manager, Operator — только свой аккаунт ($2 = CurrentUser.Id)]
-- Сменить пароль (password_hash — новый BCrypt-хеш)
-- UPDATE users SET password_hash = $1 WHERE id = $2;

-- [Роль: Admin]
-- Удалить пользователя (только если не является создателем аренд)
-- DELETE FROM users WHERE id = $1
--   AND NOT EXISTS (SELECT 1 FROM rentals WHERE created_by = $1);

-- ============================================================
-- ЗАПРОСЫ ДЛЯ УПРАВЛЕНИЯ ТЕХНИКОЙ
-- ============================================================

-- [Роль: Admin, Manager, Operator]
-- Список техники с категорией и статусом
-- SELECT e.id, e.name, c.name AS category, e.description, e.daily_rate, es.name AS status
-- FROM equipment e
-- JOIN categories c ON c.id = e.category_id
-- JOIN equipment_statuses es ON es.id = e.status_id
-- ORDER BY e.created_at DESC;

-- [Роль: Admin, Manager]
-- Добавить технику
-- INSERT INTO equipment (name, category_id, description, daily_rate, status_id)
-- VALUES ($1, $2, $3, $4, $5)
-- RETURNING id, name, daily_rate, created_at;

-- [Роль: Admin, Manager]
-- Редактировать технику
-- UPDATE equipment
-- SET name = $1, category_id = $2, description = $3, daily_rate = $4, status_id = $5
-- WHERE id = $6;

-- [Роль: Admin]
-- Удалить технику (только если нет активных аренд)
-- DELETE FROM equipment WHERE id = $1
--   AND NOT EXISTS (SELECT 1 FROM rentals WHERE equipment_id = $1 AND status_id = 1);

-- ============================================================
-- ЗАПРОСЫ ДЛЯ УПРАВЛЕНИЯ КЛИЕНТАМИ
-- ============================================================

-- [Роль: Admin, Manager, Operator]
-- Список клиентов
-- SELECT id, full_name, phone, email, passport_data, client_type, company_name, created_at
-- FROM clients
-- ORDER BY created_at DESC;

-- [Роль: Admin, Manager]
-- Добавить клиента
-- INSERT INTO clients (full_name, phone, email, passport_data, client_type, company_name)
-- VALUES ($1, $2, $3, $4, $5, $6)
-- RETURNING id, full_name, created_at;

-- [Роль: Admin, Manager]
-- Редактировать клиента
-- UPDATE clients
-- SET full_name = $1, phone = $2, email = $3, passport_data = $4, client_type = $5, company_name = $6
-- WHERE id = $7;

-- [Роль: Admin]
-- Удалить клиента (только если нет аренд)
-- DELETE FROM clients WHERE id = $1
--   AND NOT EXISTS (SELECT 1 FROM rentals WHERE client_id = $1);

-- ============================================================
-- ЗАПРОСЫ ДЛЯ УПРАВЛЕНИЯ АРЕНДАМИ
-- ============================================================

-- [Роль: Admin, Manager, Operator]
-- Список аренд с деталями
-- SELECT r.id, c.full_name AS client, e.name AS equipment,
--        r.start_date, r.end_date, r.total_cost, rs.name AS status,
--        u.full_name AS created_by, r.created_at
-- FROM rentals r
-- JOIN clients c ON c.id = r.client_id
-- JOIN equipment e ON e.id = r.equipment_id
-- JOIN rental_statuses rs ON rs.id = r.status_id
-- LEFT JOIN users u ON u.id = r.created_by
-- ORDER BY r.created_at DESC;

-- [Роль: Admin, Manager, Operator]
-- Создать аренду
-- INSERT INTO rentals (client_id, equipment_id, start_date, end_date, total_cost, status_id, created_by)
-- VALUES ($1, $2, $3, $4, $5, 1, $6)
-- RETURNING id, total_cost, created_at;

-- [Роль: Admin, Manager]
-- Завершить аренду (статус → Завершена, техника → Доступна)
-- UPDATE rentals SET status_id = 2 WHERE id = $1;
-- UPDATE equipment SET status_id = 1
--   WHERE id = (SELECT equipment_id FROM rentals WHERE id = $1);

-- [Роль: Admin, Manager]
-- Отменить аренду (статус → Отменена, техника → Доступна)
-- UPDATE rentals SET status_id = 3 WHERE id = $1;
-- UPDATE equipment SET status_id = 1
--   WHERE id = (SELECT equipment_id FROM rentals WHERE id = $1);

-- ============================================================
-- ОТЧЁТНЫЕ ЗАПРОСЫ
-- ============================================================
-- ДОСТУП: Admin, Manager (Operator не имеет доступа к разделу Отчёты)

-- [Роль: Admin, Manager]
-- Выручка по месяцам
-- SELECT DATE_TRUNC('month', end_date) AS month, SUM(total_cost) AS revenue, COUNT(*) AS count
-- FROM rentals WHERE status_id = 2
-- GROUP BY month ORDER BY month;

-- [Роль: Admin, Manager]
-- Топ клиентов по выручке
-- SELECT c.full_name, COUNT(r.id) AS rental_count, SUM(r.total_cost) AS total_spent
-- FROM clients c
-- JOIN rentals r ON r.client_id = c.id AND r.status_id = 2
-- GROUP BY c.id, c.full_name
-- ORDER BY total_spent DESC;

-- [Роль: Admin, Manager]
-- Загруженность техники (завершённые аренды)
-- SELECT e.name, c.name AS category,
--        COUNT(r.id) AS rental_count,
--        COALESCE(SUM(r.end_date - r.start_date), 0) AS total_days,
--        COALESCE(SUM(r.total_cost), 0) AS total_revenue
-- FROM equipment e
-- JOIN categories c ON c.id = e.category_id
-- LEFT JOIN rentals r ON r.equipment_id = e.id AND r.status_id = 2
-- GROUP BY e.id, e.name, c.name
-- ORDER BY total_revenue DESC NULLS LAST;

-- ============================================================
-- ТАБЛИЦА АУДИТА (для триггера логирования)
-- ============================================================

CREATE TABLE audit_log (
    id SERIAL PRIMARY KEY,
    table_name VARCHAR(100) NOT NULL,
    operation VARCHAR(10) NOT NULL CHECK (operation IN ('INSERT', 'UPDATE', 'DELETE')),
    record_id INT,
    old_data JSONB,
    new_data JSONB,
    changed_by VARCHAR(100),
    changed_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_audit_log_table ON audit_log(table_name);
CREATE INDEX idx_audit_log_date ON audit_log(changed_at);

-- ============================================================
-- ПРЕДСТАВЛЕНИЯ (VIEW) — минимум 3
-- ============================================================

-- VIEW 1: Активные аренды с полной информацией
CREATE OR REPLACE VIEW v_active_rentals AS
SELECT
    r.id AS rental_id,
    c.full_name AS client_name,
    c.phone AS client_phone,
    c.client_type,
    e.name AS equipment_name,
    cat.name AS category_name,
    e.daily_rate,
    r.start_date,
    r.end_date,
    (r.end_date - r.start_date) AS rental_days,
    r.total_cost,
    rs.name AS status,
    u.full_name AS created_by_name,
    r.created_at
FROM rentals r
JOIN clients c ON c.id = r.client_id
JOIN equipment e ON e.id = r.equipment_id
JOIN categories cat ON cat.id = e.category_id
JOIN rental_statuses rs ON rs.id = r.status_id
LEFT JOIN users u ON u.id = r.created_by
WHERE r.status_id = 1
ORDER BY r.end_date ASC;

-- VIEW 2: Загруженность техники (статистика)
CREATE OR REPLACE VIEW v_equipment_utilization AS
SELECT
    e.id AS equipment_id,
    e.name AS equipment_name,
    cat.name AS category_name,
    es.name AS current_status,
    e.daily_rate,
    COUNT(r.id) FILTER (WHERE r.status_id = 2) AS completed_rentals,
    COALESCE(SUM(r.end_date - r.start_date) FILTER (WHERE r.status_id = 2), 0) AS total_days_rented,
    COALESCE(SUM(r.total_cost) FILTER (WHERE r.status_id = 2), 0::NUMERIC) AS total_revenue,
    COUNT(r.id) FILTER (WHERE r.status_id = 1) AS active_rentals
FROM equipment e
JOIN categories cat ON cat.id = e.category_id
JOIN equipment_statuses es ON es.id = e.status_id
LEFT JOIN rentals r ON r.equipment_id = e.id
GROUP BY e.id, e.name, cat.name, es.name, e.daily_rate
ORDER BY total_revenue DESC;

-- VIEW 3: Дашборд менеджера (сводная информация без раздела пользователей)
CREATE OR REPLACE VIEW v_manager_dashboard AS
SELECT
    (SELECT COUNT(*) FROM equipment) AS total_equipment,
    (SELECT COUNT(*) FROM equipment WHERE status_id = 1) AS available_equipment,
    (SELECT COUNT(*) FROM equipment WHERE status_id = 2) AS rented_equipment,
    (SELECT COUNT(*) FROM clients) AS total_clients,
    (SELECT COUNT(*) FROM rentals WHERE status_id = 1) AS active_rentals,
    (SELECT COALESCE(SUM(total_cost), 0) FROM rentals WHERE status_id = 2) AS total_revenue,
    (SELECT COALESCE(SUM(total_cost), 0) FROM rentals WHERE status_id = 2
        AND end_date >= DATE_TRUNC('month', CURRENT_DATE)::DATE) AS revenue_this_month;

-- ============================================================
-- ТРИГГЕРЫ — минимум 3
-- ============================================================

-- ТРИГГЕР 1: При создании аренды — автоматически обновить статус техники на "В аренде"
CREATE OR REPLACE FUNCTION fn_rental_set_equipment_busy()
RETURNS TRIGGER AS $$
BEGIN
    UPDATE equipment SET status_id = 2 WHERE id = NEW.equipment_id;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_rental_equipment_busy
    AFTER INSERT ON rentals
    FOR EACH ROW
    WHEN (NEW.status_id = 1)
    EXECUTE FUNCTION fn_rental_set_equipment_busy();

-- ТРИГГЕР 2: При завершении/отмене аренды — вернуть технику в "Доступна"
CREATE OR REPLACE FUNCTION fn_rental_restore_equipment()
RETURNS TRIGGER AS $$
BEGIN
    IF OLD.status_id = 1 AND NEW.status_id IN (2, 3) THEN
        UPDATE equipment SET status_id = 1 WHERE id = NEW.equipment_id;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_rental_restore_equipment
    AFTER UPDATE OF status_id ON rentals
    FOR EACH ROW
    EXECUTE FUNCTION fn_rental_restore_equipment();

-- ТРИГГЕР 3: Аудит-логирование операций над таблицей rentals
CREATE OR REPLACE FUNCTION fn_audit_rentals()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        INSERT INTO audit_log (table_name, operation, record_id, new_data)
        VALUES ('rentals', 'INSERT', NEW.id, row_to_json(NEW)::JSONB);
        RETURN NEW;
    ELSIF TG_OP = 'UPDATE' THEN
        INSERT INTO audit_log (table_name, operation, record_id, old_data, new_data)
        VALUES ('rentals', 'UPDATE', NEW.id, row_to_json(OLD)::JSONB, row_to_json(NEW)::JSONB);
        RETURN NEW;
    ELSIF TG_OP = 'DELETE' THEN
        INSERT INTO audit_log (table_name, operation, record_id, old_data)
        VALUES ('rentals', 'DELETE', OLD.id, row_to_json(OLD)::JSONB);
        RETURN OLD;
    END IF;
    RETURN NULL;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_audit_rentals
    AFTER INSERT OR UPDATE OR DELETE ON rentals
    FOR EACH ROW
    EXECUTE FUNCTION fn_audit_rentals();

-- ============================================================
-- ХРАНИМЫЕ ПРОЦЕДУРЫ — минимум 3
-- ============================================================

-- ПРОЦЕДУРА 1: Создание аренды с проверкой доступности техники
CREATE OR REPLACE PROCEDURE sp_create_rental(
    p_client_id INT,
    p_equipment_id INT,
    p_start_date DATE,
    p_end_date DATE,
    p_created_by INT
)
LANGUAGE plpgsql AS $$
DECLARE
    v_daily_rate NUMERIC(10,2);
    v_days INT;
    v_total NUMERIC(12,2);
    v_status INT;
BEGIN
    -- Проверить доступность техники
    SELECT status_id, daily_rate INTO v_status, v_daily_rate
    FROM equipment WHERE id = p_equipment_id;

    IF v_status IS NULL THEN
        RAISE EXCEPTION 'Техника с ID % не найдена', p_equipment_id;
    END IF;

    IF v_status != 1 THEN
        RAISE EXCEPTION 'Техника недоступна (текущий статус: %)', v_status;
    END IF;

    -- Проверить даты
    IF p_end_date <= p_start_date THEN
        RAISE EXCEPTION 'Дата окончания должна быть позже даты начала';
    END IF;

    -- Рассчитать стоимость
    v_days := p_end_date - p_start_date;
    v_total := v_daily_rate * v_days;

    -- Создать аренду (триггер автоматически обновит статус техники)
    INSERT INTO rentals (client_id, equipment_id, start_date, end_date, total_cost, status_id, created_by)
    VALUES (p_client_id, p_equipment_id, p_start_date, p_end_date, v_total, 1, p_created_by);
END;
$$;

-- ПРОЦЕДУРА 2: Расчёт выручки за период с группировкой по месяцам
CREATE OR REPLACE PROCEDURE sp_monthly_revenue(
    p_date_from DATE,
    p_date_to DATE,
    INOUT result REFCURSOR DEFAULT 'revenue_cursor'
)
LANGUAGE plpgsql AS $$
BEGIN
    OPEN result FOR
        SELECT
            DATE_TRUNC('month', r.end_date)::DATE AS month,
            COUNT(*) AS rental_count,
            SUM(r.total_cost) AS revenue
        FROM rentals r
        WHERE r.status_id = 2
          AND r.end_date >= p_date_from
          AND r.end_date <= p_date_to
        GROUP BY DATE_TRUNC('month', r.end_date)
        ORDER BY month;
END;
$$;

-- ПРОЦЕДУРА 3: Безопасная деактивация пользователя с проверкой активных аренд
CREATE OR REPLACE PROCEDURE sp_deactivate_user(
    p_user_id INT
)
LANGUAGE plpgsql AS $$
DECLARE
    v_active_count INT;
    v_login VARCHAR(100);
BEGIN
    -- Получить логин
    SELECT login INTO v_login FROM users WHERE id = p_user_id;
    IF v_login IS NULL THEN
        RAISE EXCEPTION 'Пользователь с ID % не найден', p_user_id;
    END IF;

    -- Проверить активные аренды
    SELECT COUNT(*) INTO v_active_count
    FROM rentals WHERE created_by = p_user_id AND status_id = 1;

    IF v_active_count > 0 THEN
        RAISE EXCEPTION 'Невозможно деактивировать пользователя %: % активных аренд', v_login, v_active_count;
    END IF;

    -- Деактивировать
    UPDATE users SET is_active = FALSE WHERE id = p_user_id;

    -- Записать в аудит
    INSERT INTO audit_log (table_name, operation, record_id, new_data, changed_by)
    VALUES ('users', 'UPDATE', p_user_id,
            jsonb_build_object('action', 'deactivate', 'login', v_login),
            'system');
END;
$$;
