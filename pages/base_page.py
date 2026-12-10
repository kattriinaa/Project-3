"""Базовий клас для всіх Page Object."""
import logging
from typing import List, Optional, Tuple

import allure
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

from utils.config import DEFAULT_TIMEOUT

Locator = Tuple[str, str]

logger = logging.getLogger(__name__)


class BasePage:
    """Обгортки над Selenium: усі дії виконуються через WebDriverWait."""

    def __init__(self, driver: WebDriver, timeout: int = DEFAULT_TIMEOUT):
        self.driver = driver
        self.timeout = timeout
        self.wait = WebDriverWait(driver, timeout)

    # ---------- Навігація ----------
    def open_url(self, url: str) -> None:
        """Відкриває вказану адресу."""
        with allure.step(f"Відкрити адресу {url}"):
            logger.info("Відкриття %s", url)
            self.driver.get(url)

    @property
    def current_url(self) -> str:
        return self.driver.current_url

    def wait_for_url_contains(self, fragment: str) -> bool:
        """Чекає, поки URL міститиме вказаний фрагмент."""
        return self.wait.until(
            EC.url_contains(fragment),
            message=f"URL не містить '{fragment}'",
        )

    # ---------- Пошук елементів ----------
    def find(self, locator: Locator) -> WebElement:
        """Повертає видимий елемент (Explicit Wait)."""
        return self.wait.until(
            EC.visibility_of_element_located(locator),
            message=f"Елемент {locator} не з'явився за {self.timeout} с",
        )

    def find_all(self, locator: Locator) -> List[WebElement]:
        """Повертає всі видимі елементи за локатором."""
        return self.wait.until(
            EC.visibility_of_all_elements_located(locator),
            message=f"Елементи {locator} не з'явилися за {self.timeout} с",
        )

    # ---------- Дії ----------
    def click(self, locator: Locator) -> None:
        """Клікає по елементу після очікування його клікабельності."""
        logger.debug("Клік по %s", locator)
        self.wait.until(
            EC.element_to_be_clickable(locator),
            message=f"Елемент {locator} не став клікабельним",
        ).click()

    def type_text(self, locator: Locator, text: str) -> None:
        """Очищує поле та вводить текст."""
        element = self.find(locator)
        element.clear()
        element.send_keys(text)

    def select_by_value(self, locator: Locator, value: str) -> None:
        """Обирає значення у випадному списку <select>."""
        Select(self.find(locator)).select_by_value(value)

    # ---------- Отримання даних ----------
    def get_text(self, locator: Locator) -> str:
        """Повертає текст елемента."""
        return self.find(locator).text.strip()

    def get_texts(self, locator: Locator) -> List[str]:
        """Повертає тексти всіх елементів за локатором."""
        return [element.text.strip() for element in self.find_all(locator)]

    def is_visible(self, locator: Locator,
                   timeout: Optional[int] = None) -> bool:
        """Перевіряє, чи елемент з'явився на сторінці."""
        try:
            WebDriverWait(self.driver, timeout or self.timeout).until(
                EC.visibility_of_element_located(locator)
            )
            return True
        except TimeoutException:
            return False

    def is_invisible(self, locator: Locator,
                     timeout: Optional[int] = None) -> bool:
        """Перевіряє, що елемент зник або відсутній на сторінці."""
        try:
            return WebDriverWait(self.driver, timeout or self.timeout).until(
                EC.invisibility_of_element_located(locator)
            )
        except TimeoutException:
            return False
