"""Сторінки оформлення замовлення (Checkout: крок 1, крок 2, завершення)."""
import re
from typing import List

import allure
from selenium.webdriver.common.by import By

from pages.base_page import BasePage
from utils.data_generator import Customer


class CheckoutPage(BasePage):
    # Крок 1 — інформація про покупця
    STEP_ONE_PATH = "checkout-step-one.html"
    FIRST_NAME_INPUT = (By.ID, "first-name")
    LAST_NAME_INPUT = (By.ID, "last-name")
    POSTAL_CODE_INPUT = (By.ID, "postal-code")
    CONTINUE_BUTTON = (By.ID, "continue")
    ERROR_MESSAGE = (By.CSS_SELECTOR, "[data-test='error']")

    # Крок 2 — огляд замовлення
    STEP_TWO_PATH = "checkout-step-two.html"
    OVERVIEW_ITEM_NAMES = (By.CSS_SELECTOR, ".cart_item .inventory_item_name")
    ITEM_TOTAL_LABEL = (By.CLASS_NAME, "summary_subtotal_label")
    TAX_LABEL = (By.CLASS_NAME, "summary_tax_label")
    TOTAL_LABEL = (By.CLASS_NAME, "summary_total_label")
    FINISH_BUTTON = (By.ID, "finish")

    # Завершення
    COMPLETE_PATH = "checkout-complete.html"
    COMPLETE_HEADER = (By.CLASS_NAME, "complete-header")
    BACK_HOME_BUTTON = (By.ID, "back-to-products")

    @staticmethod
    def _parse_amount(text: str) -> float:
        """'Item total: $29.99' -> 29.99"""
        match = re.search(r"\$([\d.]+)", text)
        if not match:
            raise ValueError(f"Не вдалося знайти суму в тексті: {text!r}")
        return float(match.group(1))

    # ---------- Крок 1 ----------
    @allure.step("Перевірити, що відкрито форму доставки")
    def is_step_one_opened(self) -> bool:
        return self.wait_for_url_contains(self.STEP_ONE_PATH)

    def fill_shipping_info(self, customer: Customer) -> None:
        # Allure перетворює параметри на рядки перед підстановкою в
        # заголовок, тому атрибути об'єкта форматуємо через f-рядок.
        with allure.step(
            "Користувач заповнює форму доставки: "
            f"ім'я «{customer.first_name}», "
            f"прізвище «{customer.last_name}», "
            f"індекс «{customer.postal_code}»"
        ):
            self.type_text(self.FIRST_NAME_INPUT, customer.first_name)
            self.type_text(self.LAST_NAME_INPUT, customer.last_name)
            self.type_text(self.POSTAL_CODE_INPUT, customer.postal_code)

    @allure.step("Користувач натискає кнопку «Continue»")
    def click_continue(self) -> None:
        self.click(self.CONTINUE_BUTTON)

    @allure.step("Отримати текст помилки у формі доставки")
    def get_error_message(self) -> str:
        return self.get_text(self.ERROR_MESSAGE)

    # ---------- Крок 2 ----------
    @allure.step("Перевірити, що відкрито сторінку огляду замовлення")
    def is_step_two_opened(self) -> bool:
        return self.wait_for_url_contains(self.STEP_TWO_PATH)

    @allure.step("Отримати назви товарів в огляді замовлення")
    def get_overview_product_names(self) -> List[str]:
        return self.get_texts(self.OVERVIEW_ITEM_NAMES)

    @allure.step("Отримати суму товарів без податку")
    def get_item_total(self) -> float:
        return self._parse_amount(self.get_text(self.ITEM_TOTAL_LABEL))

    @allure.step("Отримати суму податку")
    def get_tax(self) -> float:
        return self._parse_amount(self.get_text(self.TAX_LABEL))

    @allure.step("Отримати загальну суму замовлення")
    def get_total(self) -> float:
        return self._parse_amount(self.get_text(self.TOTAL_LABEL))

    @allure.step("Користувач натискає кнопку «Finish»")
    def click_finish(self) -> None:
        self.click(self.FINISH_BUTTON)

    # ---------- Завершення ----------
    @allure.step("Отримати фінальне повідомлення")
    def get_complete_message(self) -> str:
        self.wait_for_url_contains(self.COMPLETE_PATH)
        return self.get_text(self.COMPLETE_HEADER)

    @allure.step("Користувач повертається до каталогу")
    def back_home(self) -> None:
        self.click(self.BACK_HOME_BUTTON)
