"""Глобальні налаштування фреймворку.

Значення можна перевизначити змінними середовища, наприклад:
    BASE_URL, DEFAULT_TIMEOUT, BROWSER, HEADLESS.
"""
import os

BASE_URL = os.getenv("BASE_URL", "https://www.saucedemo.com/")
DEFAULT_TIMEOUT = int(os.getenv("DEFAULT_TIMEOUT", "10"))
BROWSER = os.getenv("BROWSER", "chrome").lower()
HEADLESS = os.getenv("HEADLESS", "true").lower() in ("1", "true", "yes")


class Users:
    """Тестові користувачі Swag Labs."""

    STANDARD = "standard_user"
    LOCKED_OUT = "locked_out_user"
    PASSWORD = "secret_sauce"


class Products:
    """Назви товарів, які використовуються в тестах."""

    BACKPACK = "Sauce Labs Backpack"
    BIKE_LIGHT = "Sauce Labs Bike Light"
    BOLT_T_SHIRT = "Sauce Labs Bolt T-Shirt"


class Messages:
    """Очікувані тексти повідомлень."""

    ORDER_COMPLETE = "Thank you for your order!"
    LOCKED_OUT = "Sorry, this user has been locked out."
    WRONG_CREDENTIALS = (
        "Username and password do not match any user in this service"
    )
    USERNAME_REQUIRED = "Username is required"
    FIRST_NAME_REQUIRED = "First Name is required"
    LAST_NAME_REQUIRED = "Last Name is required"
    POSTAL_CODE_REQUIRED = "Postal Code is required"
