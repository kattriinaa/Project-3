"""Тести кошика та оформлення замовлення."""
from dataclasses import replace

import allure
import pytest

from utils.config import Messages, Products


@allure.epic("TechStore")
@allure.feature("Кошик і оформлення замовлення")
class TestCheckout:

    @allure.story("Кошик")
    @allure.title("Доданий товар відображається у кошику")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    def test_added_product_is_in_cart(self, logged_in, cart_page):
        logged_in.add_product_to_cart(Products.BOLT_T_SHIRT)
        logged_in.open_cart()
        assert cart_page.is_opened()
        assert cart_page.get_product_names() == [Products.BOLT_T_SHIRT]

    @allure.story("Валідація форми доставки")
    @allure.title("Форма доставки без поля «{field}» показує помилку")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    # Таблиця рішень зі скілу test-design (правила R2–R4,
    # docs/demo/test-design-checkout.md)
    @pytest.mark.parametrize("field, message", [
        ("first_name", Messages.FIRST_NAME_REQUIRED),
        ("last_name", Messages.LAST_NAME_REQUIRED),
        ("postal_code", Messages.POSTAL_CODE_REQUIRED),
    ])
    def test_checkout_requires_field(self, logged_in, cart_page,
                                     checkout_page, customer, field, message):
        logged_in.add_product_to_cart(Products.BACKPACK)
        logged_in.open_cart()
        cart_page.click_checkout()
        checkout_page.fill_shipping_info(replace(customer, **{field: ""}))
        checkout_page.click_continue()
        assert message in checkout_page.get_error_message()

    @allure.story("Розрахунок суми")
    @allure.title("Загальна сума = сума товарів + податок")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.regression
    def test_order_total_is_calculated_correctly(self, logged_in, cart_page,
                                                 checkout_page, customer):
        products = [Products.BACKPACK, Products.BIKE_LIGHT]
        for product in products:
            logged_in.add_product_to_cart(product)
        logged_in.open_cart()
        cart_page.click_checkout()
        checkout_page.fill_shipping_info(customer)
        checkout_page.click_continue()

        assert sorted(checkout_page.get_overview_product_names()) == \
            sorted(products)
        item_total = checkout_page.get_item_total()
        tax = checkout_page.get_tax()
        assert checkout_page.get_total() == pytest.approx(item_total + tax)
