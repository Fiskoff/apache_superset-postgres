"""
setup_demo.py — регистрирует в локальном Superset подключение к coal_demo,
датасет и пустой опубликованный дашборд (через REST API, под admin).

Запуск (после `docker compose up -d` и загрузки demo_data.sql):
    python setup_demo.py

Идемпотентно: при повторном запуске находит существующие объекты по имени.
"""
from __future__ import annotations

import os
import sys

import requests

BASE_URL = os.environ.get("SUPERSET_URL", "http://localhost:8088")
USERNAME = os.environ.get("SUPERSET_USER", "admin")
PASSWORD = os.environ.get("SUPERSET_PASSWORD", "admin")

DB_NAME = "coal_demo"
DB_URI = "postgresql+psycopg2://superset:superset@db:5432/coal_demo"
DATASET_TABLE = "truck_models_facts_and_plans"
DASHBOARD_TITLE = "Эффективность (demo)"

session = requests.Session()


def login() -> None:
    resp = session.post(
        f"{BASE_URL}/api/v1/security/login",
        json={"username": USERNAME, "password": PASSWORD, "provider": "db", "refresh": True},
        timeout=30,
    )
    if resp.status_code != 200:
        print(f"LOGIN FAILED: {resp.status_code} {resp.text[:300]}")
        sys.exit(1)
    session.headers["Authorization"] = f"Bearer {resp.json()['access_token']}"


def find_by_name(path: str, name_field: str, name: str):
    """Ищет объект в list-эндпоинте по точному имени, возвращает dict или None."""
    resp = session.get(f"{BASE_URL}{path}", timeout=30)
    resp.raise_for_status()
    for item in resp.json().get("result", []):
        if item.get(name_field) == name:
            return item
    return None


def get_or_create(path: str, name_field: str, name: str, payload: dict):
    existing = find_by_name(path, name_field, name)
    if existing:
        print(f"  уже существует: {name!r} (id={existing.get('id')})")
        return existing["id"]
    resp = session.post(f"{BASE_URL}{path}", json=payload, timeout=60)
    if resp.status_code != 201:
        print(f"  ОШИБКА создания {name!r}: {resp.status_code} {resp.text[:500]}")
        sys.exit(1)
    obj_id = resp.json()["id"]
    print(f"  создан: {name!r} (id={obj_id})")
    return obj_id


def main() -> None:
    login()
    print(f"OK: залогинились в {BASE_URL} как {USERNAME}")

    print("[1/3] Подключение к базе coal_demo")
    db_id = get_or_create(
        "/api/v1/database/",
        "database_name",
        DB_NAME,
        {
            "database_name": DB_NAME,
            "sqlalchemy_uri": DB_URI,
            "expose_in_sqllab": True,
        },
    )

    print("[2/3] Датасет truck_models_facts_and_plans")
    dataset_id = get_or_create(
        "/api/v1/dataset/",
        "table_name",
        DATASET_TABLE,
        {
            "database": db_id,
            "schema": "public",
            "table_name": DATASET_TABLE,
        },
    )

    print("[3/3] Дашборд (пустой, published=true)")
    dashboard_id = get_or_create(
        "/api/v1/dashboard/",
        "dashboard_title",
        DASHBOARD_TITLE,
        {
            "dashboard_title": DASHBOARD_TITLE,
            "published": True,
        },
    )

    print()
    print("Готово. ID для экспериментов:")
    print(f"  database_id={db_id}  dataset_id={dataset_id}  dashboard_id={dashboard_id}")
    print()
    print("Проверка доступа из Python:")
    print(f"  python superset_client.py --dashboard-id {dashboard_id}")
    print(f"UI: {BASE_URL}/superset/dashboard/{dashboard_id}/  (admin/admin)")


if __name__ == "__main__":
    main()
