# Учебный стенд: Apache Superset 5.0.0 + PostgreSQL

Локальная песочница для экспериментов с REST API Superset (объектный доступ к дашбордам,
роли, JWT-логин) без риска для боя. Тематика данных — угольный разрез, аналог боевого
датасета `truck_models_facts_and_plans`.

## Что внутри

| Файл | Назначение |
|---|---|
| `docker-compose.yml` | Superset **5.0.0-dev** + PostgreSQL 16 + Redis. Инициализация Superset выполняется автоматически при старте |
| `init/demo_data.sql` | База `coal_demo`: таблица `truck_models_facts_and_plans` (18 строк: 3 даты × 3 марки × 2 смены), справочники `truck_models`, `filials` |
| `setup_demo.py` | Через API создаёт подключение к `coal_demo`, датасет и пустой опубликованный дашборд «Эффективность (demo)» |
| `superset_client.py` | Read-only диагностика API из Python: списки дашбордов/датасетов, `GET /api/v1/dashboard/{id}`, проверка `/me/`, `/role/` |

Почему тег `-dev`: в `-dev`-сборках образа есть `psycopg2-binary`, необходимый для
Postgres-метабазы (официальная рекомендация для compose + Postgres).
Если на проде другой patch 5.0.x — поменяй тег в `docker-compose.yml` на тот же.

## Требования

- Docker Desktop с WSL2-backend (Windows), ≥ 6 ГБ RAM для контейнеров
- Python с `requests` (подойдёт твой `.venv`: `uv pip install -r requirements.txt`)

## Запуск (PowerShell, из папки superset-docker)

```powershell
# 1. Поднять контейнеры (первая загрузка образа ~2-3 ГБ)
docker compose up -d

# 2. Дождаться инициализации Superset: миграции, создание admin, superset init.
#    Готовность — строки "Listening at: http://0.0.0.0:8088" / "Running on".
docker compose logs -f superset     # Ctrl+C для выхода из логов (контейнеры не остановятся)

# 3. Наполнить Postgres тестовыми данными (создаст базу coal_demo)
docker exec superset_postgres psql -U superset -d superset -v ON_ERROR_STOP=1 -f /init/demo_data.sql
#    В конце psql сам покажет среднее плечо факт/план по маркам — данные на месте.

# 4. Зарегистрировать в Superset подключение, датасет и дашборд
python setup_demo.py
#    Запомни dashboard_id из вывода.

# 5. Диагностика API из Python
python superset_client.py --dashboard-id 1     # подставь свой dashboard_id
```

UI: http://localhost:8088 — логин `admin` / пароль `admin`.

## Что проверяем на стенде (наши гипотезы с прода)

1. `GET /api/v1/me/` с Bearer-токеном → ожидаем 401 (на Superset < 6.1 эндпоинт
   смотрит только на сессионную куку). Если стенд повторит — поведение прода штатное.
2. `GET /api/v1/role/` и `/api/v1/security/roles/` под admin → есть ли они вообще
   в чистом 5.x (на проде оба 404).
3. `GET /api/v1/dashboard/{id}` под admin → 200. Дальше создадим пользователя
   с урезанной ролью (аналог `uat`) и воспроизведём 404, затем будем подбирать
   грант, который превращает его в 200.

## Подключение к Postgres с хоста

`localhost:5433`, user/password/db: `superset` / `superset` / `coal_demo`
(метабаза Superset — `superset`). DBeaver/pgAdmin подойдут.

Изнутри docker-сети (строка подключения в Superset): хост `db`, порт `5432`.

## Полезные команды

```powershell
docker compose ps                    # состояние контейнеров
docker compose logs superset --tail 50
docker compose stop                  # остановить (данные сохранятся)
docker compose start                 # запустить снова
docker compose down -v               # удалить всё, включая данные (чистый перезапуск)
```

Повторный `setup_demo.py` безопасен: существующие объекты находятся по имени и не
дублируются. Повторный `demo_data.sql` упадёт на `CREATE DATABASE` — для чистой
заливки сделай `docker compose down -v` и начни с шага 1.

## Траблшутинг

- **Порт 8088 занят** — поменяй в compose `"8088:8088"` на `"8089:8088"` (и `SUPERSET_URL`
  для скриптов: `$env:SUPERSET_URL="http://localhost:8089"`).
- **`create-admin` пишет, что пользователь существует** — нормально при повторном старте.
- **Superset долго не отвечает** — первая инициализация (миграции + `superset init`)
  занимает 1–3 минуты; смотри `docker compose logs -f superset`.
