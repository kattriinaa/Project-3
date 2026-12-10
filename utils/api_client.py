"""Тонкий клієнт для API-тестів на основі requests."""
import logging
import os
from typing import Any, Optional

import allure
import requests

logger = logging.getLogger(__name__)

API_BASE_URL = os.getenv("API_BASE_URL",
                         "https://jsonplaceholder.typicode.com")
API_TIMEOUT = int(os.getenv("API_TIMEOUT", "15"))


class ApiClient:
    """Обгортка над requests.Session з логуванням і кроками Allure.

    Токен (якщо потрібен) береться лише зі змінної середовища API_TOKEN —
    у коді секретів немає.
    """

    def __init__(self, base_url: str = API_BASE_URL,
                 token: Optional[str] = None):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update({"Accept": "application/json"})
        token = token or os.getenv("API_TOKEN")
        if token:
            self.session.headers["Authorization"] = f"Bearer {token}"

    def request(self, method: str, path: str, **kwargs: Any):
        url = f"{self.base_url}/{path.lstrip('/')}"
        with allure.step(f"{method} {path}"):
            logger.info("%s %s", method, url)
            response = self.session.request(
                method, url, timeout=API_TIMEOUT, **kwargs)
            logger.info("Відповідь %s за %.0f мс", response.status_code,
                        response.elapsed.total_seconds() * 1000)
            allure.attach(response.text[:2000], name=f"Відповідь {method}",
                          attachment_type=allure.attachment_type.JSON)
            return response

    def get(self, path: str, **kwargs: Any):
        return self.request("GET", path, **kwargs)

    def post(self, path: str, **kwargs: Any):
        return self.request("POST", path, **kwargs)

    def put(self, path: str, **kwargs: Any):
        return self.request("PUT", path, **kwargs)

    def delete(self, path: str, **kwargs: Any):
        return self.request("DELETE", path, **kwargs)

    def close(self) -> None:
        self.session.close()
