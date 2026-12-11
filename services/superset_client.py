import logging

import requests

from config import settings

logger = logging.getLogger(__name__)


class SupersetAPIError(Exception):
    def __init__(self, message: str, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code


class SupersetClient:
    LOGIN_PATH = "/api/v1/security/login"

    def __init__(self, superset_settings=None) -> None:
        self._settings = superset_settings or settings.superset
        self._session = requests.Session()
        self._access_token: str | None = None

    @property
    def _base_url(self) -> str:
        return self._settings.url.rstrip("/")

    def login(self) -> None:
        payload = {
            "username": self._settings.user,
            "password": self._settings.password,
            "provider": "db",
            "refresh": True,
        }
        response = self._session.post(
            f"{self._base_url}{self.LOGIN_PATH}",
            json=payload,
            timeout=self._settings.timeout,
        )
        data = self._parse_json(response)
        self._access_token = data["access_token"]
        logger.info("Логин в Superset выполнен, получен access_token")

    def _request(self, method: str, path: str, **kwargs) -> dict:
        url = f"{self._base_url}{path}"
        headers = kwargs.pop("headers", {})
        if self._access_token:
            headers["Authorization"] = f"Bearer {self._access_token}"
        response = self._session.request(
            method, url, headers=headers, timeout=self._settings.timeout, **kwargs
        )
        return self._parse_json(response)

    @staticmethod
    def _parse_json(response: requests.Response) -> dict:
        if not response.ok:
            raise SupersetAPIError(
                f"Superset вернул {response.status_code}: {response.text[:500]}",
                status_code=response.status_code,
            )
        try:
            return response.json()
        except ValueError as exc:
            raise SupersetAPIError(
                f"Невалидный JSON в ответе: {response.text[:500]}"
            ) from exc