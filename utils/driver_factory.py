"""Створення та налаштування WebDriver."""
import os

from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.remote.webdriver import WebDriver


def _chrome(headless: bool) -> WebDriver:
    options = ChromeOptions()
    if headless:
        options.add_argument("--headless=new")
    for arg in (
        "--window-size=1920,1080",
        "--no-sandbox",
        "--disable-dev-shm-usage",
        "--disable-gpu",
        "--disable-notifications",
        "--incognito",
    ):
        options.add_argument(arg)
    # Вимикаємо менеджер паролів Chrome, щоб спливаюче вікно
    # «Змініть пароль» не заважало тестам після логіну.
    options.add_experimental_option("prefs", {
        "credentials_enable_service": False,
        "profile.password_manager_enabled": False,
        "profile.password_manager_leak_detection": False,
    })

    # У Docker браузер і драйвер встановлені з apt — шляхи беремо з env.
    chrome_bin = os.getenv("CHROME_BIN")
    if chrome_bin:
        options.binary_location = chrome_bin
    driver_path = os.getenv("CHROMEDRIVER_PATH")
    service = ChromeService(executable_path=driver_path) if driver_path \
        else ChromeService()
    return webdriver.Chrome(service=service, options=options)


def _firefox(headless: bool) -> WebDriver:
    options = FirefoxOptions()
    if headless:
        options.add_argument("-headless")
    options.add_argument("--width=1920")
    options.add_argument("--height=1080")
    return webdriver.Firefox(options=options)


def create_driver(browser: str = "chrome", headless: bool = True) -> WebDriver:
    """Повертає налаштований екземпляр WebDriver."""
    factories = {"chrome": _chrome, "firefox": _firefox}
    if browser not in factories:
        raise ValueError(f"Непідтримуваний браузер: {browser}")
    driver = factories[browser](headless)
    driver.implicitly_wait(0)  # працюємо лише з явними очікуваннями
    return driver
