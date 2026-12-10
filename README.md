# Учебный стенд: Apache Superset + PostgreSQL

## Что внутри

- **PostgreSQL 16** — база данных с демо-данными интернет-магазина (клиенты, товары, заказы)
- **Apache Superset 4.1.1** — BI-платформа для визуализации

## Запуск

### 1. Поднимаем контейнеры

```bash
docker compose up -d
```

Ждём ~1 минуту, пока Superset инициализируется.

### 2. Создаём админа Superset

```bash
docker exec -it superset_app superset fab create-admin \
  --username admin --password admin \
  --firstname Admin --lastname User --email admin@example.com
```

### 3. Инициализируем Superset

```bash
docker exec -it superset_app superset db upgrade
docker exec -it superset_app superset init
```

### 4. Наполняем PostgreSQL демо-данными

```bash
docker exec -i superset_postgres psql -U superset -d superset < init/demo_data.sql
```

Это создаёт базу `sales_demo` с таблицами `customers`, `products`, `orders` и представлением `v_sales`.

### 5. Открываем Superset

http://localhost:8088 — логин `admin` / пароль `admin`

## Подключаем базу данных

1. **Data → Databases → + Database**
2. Движок: **PostgreSQL**
3. URI соединения:

```javascript
   postgresql+psycopg2://superset:superset@db:5432/sales_demo
```

(внутри docker-сети контейнер Postgres доступен по имени `db`; если подключаетесь из Superset-контейнера — это правильный адрес)

4. **Connect**, затем **Finish**

## Первые шаги в Superset

1. **SQL Lab → SQL Editor** — можно сразу писать запросы к `sales_demo`

```sql
   SELECT * FROM v_sales LIMIT 10;
```

2. **Datasets → + Dataset** — выбрать таблицу `v_sales` → Create dataset
3. **Charts → + Chart** — выбрать датасет и тип графика
4. **Dashboards** — собирать графики на дашборд

## Полезные SQL для тренировки

```sql
-- Продажи по месяцам
SELECT month, SUM(total_amount) FROM v_sales
WHERE status = 'completed' GROUP BY month ORDER BY month;

-- Топ товаров
SELECT product, SUM(quantity) AS qty, SUM(total_amount) AS revenue
FROM v_sales WHERE status = 'completed'
GROUP BY product ORDER BY revenue DESC;

-- Продажи по городам
SELECT city, SUM(total_amount) AS revenue FROM v_sales
WHERE status = 'completed' GROUP BY city ORDER BY revenue DESC;
```

## Остановка / перезапуск

```bash
docker compose stop      # остановить
docker compose start     # запустить снова
docker compose down -v   # удалить всё вместе с данными
```