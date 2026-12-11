"""
superset_client.py — диагностика REST API локального Superset из Python.
Только чтение (read-only), ничего не меняет.

Запуск:
    python superset_client.py                      # под admin/admin
    python superset_client.py --dashboard-id 1     # + GET конкретного дашборда
    python superset_client.py --user uat --password secret   # под другим юзером

Переменные окружения: SUPERSET_URL (default http://localhost:8088).
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import requests

BASE_URL = os.environ.get("SUPERSET_URL", "http://localhost:8088")
TIMEOUT = 30


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--user", default="admin")
    parser.add_argument("--password", default="admin")
    parser.add_argument("--dashboard-id", type=int, default=None)
    return parser.parse_args()


def login(user: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/api/v1/security/login",
        json={"username": user, "password": password, "provider": "db", "refresh": True},
        timeout=TIMEOUT,
    )
    if resp.status_code != 200:
        print(f"LOGIN FAILED: {resp.status_code} {resp.text[:300]}")
        sys.exit(1)
    return resp.json()["access_token"]


def api_get(token: str, path: str):
    resp = requests.get(
        f"{BASE_URL}{path}",
        headers={"Authorization": f"Bearer {token}"},
        timeout=TIMEOUT,
    )
    try:
        body = resp.json()
    except ValueError:
        body = resp.text[:200]
    return resp.status_code, body


def show(path: str, token: str) -> None:
    status, body = api_get(token, path)
    print(f"GET {path} -> {status}")
    if not isinstance(body, dict):
        print(f"    {str(body)[:200]}")
    elif status == 200:
        result = body.get("result")
        if isinstance(result, list):
            print(f"    count={body.get('count')}")
            for item in result[:10]:
                print(
                    f"      - id={item.get('id')} "
                    f"title={item.get('dashboard_title') or item.get('table_name') or item.get('database_name')!r} "
                    f"published={item.get('published')}"
                )
        elif isinstance(result, dict):
            keys = ("id", "dashboard_title", "uuid", "published", "table_name", "owners")
            print(f"    {json.dumps({k: result.get(k) for k in keys}, ensure_ascii=False, default=str)[:400]}")
        else:
            print(f"    {json.dumps(body, ensure_ascii=False)[:300]}")
    else:
        print(f"    {json.dumps(body, ensure_ascii=False)[:300]}")
    print()


def main() -> None:
    args = parse_args()
    token = login(args.user, args.password)
    print(f"== {BASE_URL}, logged in as: {args.user} (provider=db) ==\n")

    # Эти два эндпоинта на Superset < 6.1 работают только с сессионной кукой,
    # с Bearer-токеном ждём 401/404 — проверяем, что стенд ведёт себя как прод.
    show("/api/v1/me/", token)
    show("/api/v1/me/permissions/", token)

    # Списки объектов
    show("/api/v1/dashboard/", token)
    show("/api/v1/dataset/", token)
    show("/api/v1/database/", token)

    # Ролевые эндпоинты: на проде 404 — смотрим, что отвечает чистый 5.x под admin
    show("/api/v1/role/", token)
    show("/api/v1/security/roles/", token)

    # Объектный доступ к конкретному дашборду
    if args.dashboard_id is not None:
        show(f"/api/v1/dashboard/{args.dashboard_id}", token)


if __name__ == "__main__":
    main()
