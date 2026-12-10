"""Генерація випадкових тестових даних."""
import random
import string
from dataclasses import dataclass, field

FIRST_NAMES = ["Olena", "Taras", "Iryna", "Andrii", "Sofiia", "Maksym"]
LAST_NAMES = ["Shevchenko", "Kovalenko", "Bondarenko", "Melnyk", "Tkachuk"]


def random_string(length: int = 8) -> str:
    """Повертає випадковий рядок з малих латинських літер."""
    return "".join(random.choices(string.ascii_lowercase, k=length))


def random_digits(length: int = 5) -> str:
    """Повертає випадковий рядок із цифр."""
    return "".join(random.choices(string.digits, k=length))


def random_email(domain: str = "example.com") -> str:
    """Повертає випадкову електронну адресу."""
    return f"{random_string(10)}@{domain}"


def random_password(length: int = 12) -> str:
    """Повертає випадковий пароль (літери + цифри)."""
    alphabet = string.ascii_letters + string.digits
    return "".join(random.choices(alphabet, k=length))


@dataclass
class Customer:
    """Дані покупця для форми доставки."""

    first_name: str = field(default_factory=lambda: random.choice(FIRST_NAMES))
    last_name: str = field(default_factory=lambda: random.choice(LAST_NAMES))
    postal_code: str = field(default_factory=random_digits)
    email: str = field(default_factory=random_email)


def generate_customer() -> Customer:
    """Створює покупця з випадковими даними."""
    return Customer()
