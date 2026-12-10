"""Сторінка каталогу товарів (Products)."""
from typing import List

import allure
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class InventoryPage(BasePage):
    PATH = "inventory.html"

    TITLE = (By.CLASS_NAME, "title")
    PRODUCT_NAMES = (By.CLASS_NAME, "inventory_item_name")
    PRODUCT_PRICES = (By.CLASS_NAME, "inventory_item_price")
    SORT_DROPDOWN = (By.CLASS_NAME, "product_sort_container")
    CART_LINK = (By.CLASS_NAME, "shopping_cart_link")
    CART_BADGE = (By.CLASS_NAME, "shopping_cart_badge")

    # Динамічні локатори: кнопка в картці товару з певною назвою.
    PRODUCT_BUTTON_XPATH = (
        "//div[contains(@class, 'inventory_item_name')"
        " and normalize-space()='{name}']"
        "/ancestor::div[contains(@class, 'inventory_item_description')]"
        "//button[normalize-space()='{button}']"
    )

    # Значення опцій сортування.
    SORT_NAME_ASC = "az"
    SORT_NAME_DESC = "za"
    SORT_PRICE_ASC = "lohi"
    SORT_PRICE_DESC = "hilo"

    def _product_button(self, name: str, button: str):
        return (By.XPATH,
                self.PRODUCT_BUTTON_XPATH.format(name=name, button=button))

    @allure.step("Перевірити, що відкрито сторінку каталогу")
    def is_opened(self) -> bool:
        self.wait_for_url_contains(self.PATH)
        return self.get_text(self.TITLE) == "Products"

    @allure.step("Користувач додає товар «{name}» до кошика")
    def add_product_to_cart(self, name: str) -> None:
        self.click(self._product_button(name, "Add to cart"))
        self.find(self._product_button(name, "Remove"))

    @allure.step("Користувач видаляє товар «{name}» з кошика")
    def remove_product_from_cart(self, name: str) -> None:
        self.click(self._product_button(name, "Remove"))
        self.find(self._product_button(name, "Add to cart"))

    @allure.step("Отримати кількість товарів на іконці кошика")
    def get_cart_count(self) -> int:
        if self.is_invisible(self.CART_BADGE, timeout=2):
            return 0
        return int(self.get_text(self.CART_BADGE))

    @allure.step("Користувач переходить до кошика")
    def open_cart(self) -> None:
        self.click(self.CART_LINK)

    @allure.step("Користувач сортує товари за опцією «{option}»")
    def sort_by(self, option: str) -> None:
        self.select_by_value(self.SORT_DROPDOWN, option)

    @allure.step("Отримати назви товарів у каталозі")
    def get_product_names(self) -> List[str]:
        return self.get_texts(self.PRODUCT_NAMES)

    @allure.step("Отримати ціни товарів у каталозі")
    def get_product_prices(self) -> List[float]:
        return [float(price.replace("$", ""))
                for price in self.get_texts(self.PRODUCT_PRICES)]
