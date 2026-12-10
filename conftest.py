"""Фікстури: керування драйвером, Page Objects, тестові дані, Allure."""
import platform
from pathlib import Path

import allure
import pytest

from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage
from utils import config
from utils.config import Users
from utils.data_generator import Customer, generate_customer
from utils.driver_factory import create_driver


# ---------- Параметри командного рядка ----------
def pytest_addoption(parser):
    parser.addoption(
        "--browser", action="store", default=config.BROWSER,
        choices=["chrome", "firefox"], help="Браузер для запуску тестів",
    )
    parser.addoption(
        "--headed", action="store_true", default=not config.HEADLESS,
        help="Запускати браузер з інтерфейсом (не headless)",
    )


# ---------- Результат тесту для скріншота при падінні ----------
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    setattr(item, f"rep_{report.when}", report)


# ---------- Драйвер ----------
@pytest.fixture
def driver(request):
    browser = request.config.getoption("--browser")
    headless = not request.config.getoption("--headed")

    with allure.step(f"Запуск браузера {browser} (headless={headless})"):
        web_driver = create_driver(browser, headless)

    yield web_driver

    report = getattr(request.node, "rep_call", None)
    if report is not None and report.failed:
        allure.attach(
            web_driver.get_screenshot_as_png(),
            name="Скріншот у момент падіння",
            attachment_type=allure.attachment_type.PNG,
        )
        allure.attach(
            web_driver.current_url,
            name="URL у момент падіння",
            attachment_type=allure.attachment_type.TEXT,
        )
    web_driver.quit()


# ---------- Page Objects ----------
@pytest.fixture
def login_page(driver) -> LoginPage:
    return LoginPage(driver)


@pytest.fixture
def inventory_page(driver) -> InventoryPage:
    return InventoryPage(driver)


@pytest.fixture
def cart_page(driver) -> CartPage:
    return CartPage(driver)


@pytest.fixture
def checkout_page(driver) -> CheckoutPage:
    return CheckoutPage(driver)


@pytest.fixture
def logged_in(login_page, inventory_page) -> InventoryPage:
    """Відкриває сайт і виконує вхід стандартним користувачем."""
    with allure.step("Передумова: вхід стандартним користувачем"):
        login_page.open()
        login_page.login(Users.STANDARD, Users.PASSWORD)
        assert inventory_page.is_opened(), "Каталог не відкрився після входу"
    return inventory_page


# ---------- Тестові дані ----------
@pytest.fixture
def customer() -> Customer:
    return generate_customer()


# ---------- Інформація про оточення у звіті Allure ----------
def pytest_sessionfinish(session):
    alluredir = session.config.getoption("--alluredir", default=None)
    if not alluredir:
        return
    path = Path(alluredir)
    path.mkdir(parents=True, exist_ok=True)
    browser = session.config.getoption("--browser")
    headless = not session.config.getoption("--headed")
    (path / "environment.properties").write_text(
        f"Base.URL={config.BASE_URL}\n"
        f"Browser={browser}\n"
        f"Headless={headless}\n"
        f"Python={platform.python_version()}\n"
        f"OS={platform.system()} {platform.release()}\n",
        encoding="utf-8",
    )
