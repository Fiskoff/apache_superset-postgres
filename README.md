# Учебный стенд: Apache Superset 5.0.0 + PostgreSQL



## Алгоритм запуска с нуля (только что склонировал репозиторий)

```powershell
# 0. Создай .env

# 1. Установи Python-зависимости (.venv создастся сам)
uv sync

# 2. Подними контейнеры 
docker compose up -d

# 3. Дождись инициализации Superset: миграции, создание admin, superset init.
Готовность — строки "Listening at: http://0.0.0.0:8088" / "Running on".

# 4. Залей демо-данные в Postgres
python scripts\init_db.py

# 5. Открой UI: http://localhost:8088, логин admin / admin
```

### 6. Ручная настройка через UI (один раз)

1. **Data → Databases → + Database → PostgreSQL**, SQLAlchemy URI:

   ```
   postgresql+psycopg2://superset:superset@db:5432/coal_demo
   ```

2. **Datasets → + Dataset**: база `postgresql`, схема `public`, таблица
   `truck_models_facts_and_plans` → Create dataset and create chart.
3. График: **Bar Chart**, X-axis = `model_name`, Metrics = Custom SQL
   `SUM(cargo_turnover_by_model) / SUM(weight_passport_by_model)`
   (label: «Среднее плечо факт, км») → Create chart → Save.


## Полезные команды

```powershell
docker compose ps                        # состояние контейнеров
docker compose logs superset --tail 50   # ростомтр последних 50 логов суперсета
docker compose stop / start              # остановить/запустить, данные сохранятся
docker compose down -v                   # удалить ВСЁ включая данные (чистый перезапуск)
```
