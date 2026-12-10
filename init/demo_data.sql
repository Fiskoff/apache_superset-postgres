CREATE DATABASE sales_demo;

\c sales_demo

CREATE TABLE customers (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    city TEXT NOT NULL,
    registered_at DATE NOT NULL
);

CREATE TABLE products (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    price NUMERIC(10,2) NOT NULL
);

CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    customer_id INT REFERENCES customers(id),
    product_id INT REFERENCES products(id),
    quantity INT NOT NULL,
    order_date DATE NOT NULL,
    status TEXT NOT NULL DEFAULT 'completed'
);

INSERT INTO customers (name, city, registered_at) VALUES
    ('Иван Петров', 'Москва',      '2024-01-15'),
    ('Мария Сидорова', 'Санкт-Петербург', '2024-02-03'),
    ('Олег Козлов',  'Казань',      '2024-03-11'),
    ('Анна Волкова', 'Новосибирск', '2024-04-20'),
    ('Дмитрий Орлов', 'Екатеринбург','2024-05-02'),
    ('Елена Медведева','Москва',     '2024-06-14'),
    ('Павел Зайцев', 'Санкт-Петербург','2024-07-08'),
    ('Светлана Лиса', 'Казань',     '2024-08-25');

INSERT INTO products (name, category, price) VALUES
    ('Ноутбук Pro 15',   'Электроника', 89990),
    ('Смартфон X10',     'Электроника', 49990),
    ('Наушники Air',     'Аксессуары',   9990),
    ('Клавиатура мех.',  'Аксессуары',   7490),
    ('Монитор 27"',      'Электроника', 24990),
    ('Кофеварка',        'Бытовая техника', 15990),
    ('Пылесос робот',    'Бытовая техника', 32990),
    ('Фитнес-браслет',   'Аксессуары',   5990);

INSERT INTO orders (customer_id, product_id, quantity, order_date, status) VALUES
    (1, 1, 1, '2025-01-10', 'completed'),
    (1, 3, 2, '2025-01-12', 'completed'),
    (2, 2, 1, '2025-01-15', 'completed'),
    (3, 5, 1, '2025-02-01', 'completed'),
    (4, 7, 1, '2025-02-10', 'cancelled'),
    (5, 6, 1, '2025-02-14', 'completed'),
    (6, 1, 1, '2025-03-03', 'completed'),
    (6, 8, 3, '2025-03-05', 'completed'),
    (7, 2, 2, '2025-03-20', 'completed'),
    (8, 4, 1, '2025-04-02', 'completed'),
    (2, 7, 1, '2025-04-11', 'completed'),
    (3, 2, 1, '2025-04-18', 'cancelled'),
    (1, 5, 1, '2025-05-06', 'completed'),
    (5, 3, 1, '2025-05-09', 'completed'),
    (4, 6, 1, '2025-05-21', 'completed'),
    (7, 8, 2, '2025-06-01', 'completed'),
    (8, 1, 1, '2025-06-15', 'completed'),
    (2, 4, 1, '2025-06-28', 'completed'),
    (6, 2, 1, '2025-07-03', 'completed'),
    (3, 8, 1, '2025-07-12', 'completed'),
    (5, 5, 2, '2025-07-20', 'completed'),
    (1, 6, 1, '2025-08-02', 'completed'),
    (7, 7, 1, '2025-08-11', 'completed'),
    (4, 3, 2, '2025-08-19', 'completed'),
    (8, 2, 1, '2025-09-01', 'completed'),
    (2, 8, 1, '2025-09-10', 'completed'),
    (3, 5, 1, '2025-09-22', 'completed'),
    (6, 4, 1, '2025-10-05', 'completed'),
    (5, 1, 1, '2025-10-14', 'completed'),
    (1, 7, 1, '2025-10-25', 'completed'),
    (7, 3, 1, '2025-11-03', 'completed'),
    (4, 2, 1, '2025-11-15', 'completed'),
    (8, 6, 1, '2025-11-24', 'completed'),
    (2, 1, 1, '2025-12-01', 'completed'),
    (3, 4, 1, '2025-12-05', 'completed');

CREATE OR REPLACE VIEW v_sales AS
SELECT
    o.id AS order_id,
    o.order_date,
    EXTRACT(YEAR  FROM o.order_date) AS year,
    EXTRACT(MONTH FROM o.order_date) AS month,
    EXTRACT(QUARTER FROM o.order_date) AS quarter,
    c.name AS customer,
    c.city,
    p.name AS product,
    p.category,
    p.price,
    o.quantity,
    o.quantity * p.price AS total_amount,
    o.status
FROM orders o
JOIN customers c ON c.id = o.customer_id
JOIN products p ON p.id = o.product_id;
