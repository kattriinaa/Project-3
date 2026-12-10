"""Сторінка кошика (Your Cart)."""
from typing import List

import allure
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class CartPage(BasePage):
    PATH = "cart.html"

    TITLE = (By.CLASS_NAME, "title")
    CART_ITEM_NAMES = (By.CSS_SELECTOR, ".cart_item .inventory_item_name")
    CHECKOUT_BUTTON = (By.ID, "checkout")
    CONTINUE_SHOPPING_BUTTON = (By.ID, "continue-shopping")

    @allure.step("Перевірити, що відкрито сторінку кошика")
    def is_opened(self) -> bool:
        self.wait_for_url_contains(self.PATH)
        return self.get_text(self.TITLE) == "Your Cart"

    @allure.step("Отримати назви товарів у кошику")
    def get_product_names(self) -> List[str]:
        if self.is_invisible(self.CART_ITEM_NAMES, timeout=2):
            return []
        return self.get_texts(self.CART_ITEM_NAMES)

    @allure.step("Перевірити наявність товару «{name}» у кошику")
    def has_product(self, name: str) -> bool:
        return name in self.get_product_names()

    @allure.step("Користувач натискає кнопку «Checkout»")
    def click_checkout(self) -> None:
        self.click(self.CHECKOUT_BUTTON)

    @allure.step("Користувач натискає «Continue Shopping»")
    def continue_shopping(self) -> None:
        self.click(self.CONTINUE_SHOPPING_BUTTON)
