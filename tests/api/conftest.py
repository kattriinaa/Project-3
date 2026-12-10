"""Фікстури для API-тестів."""
import pytest

from utils.api_client import ApiClient
from utils.data_generator import random_string


@pytest.fixture(scope="session")
def api():
    client = ApiClient()
    yield client
    client.close()


@pytest.fixture
def new_post():
    """Ізольовані тестові дані: унікальні для кожного тесту."""
    return {
        "title": f"qa-ai {random_string(8)}",
        "body": f"Тестовий пост {random_string(16)}",
        "userId": 1,
    }
