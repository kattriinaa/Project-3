"""Наскрізний (E2E) сценарій покупки товару."""
import allure
import pytest

from utils.config import Messages, Products, Users


@allure.epic("TechStore")
@allure.feature("Покупка товару")
@allure.story("Повний цикл покупки")
class TestBuyingProcess:

    @allure.title("Користувач успішно купує «Sauce Labs Backpack»")
    @allure.severity(allure.severity_level.BLOCKER)
    @allure.description(
        "Вхід → додавання товару → перевірка кошика → Checkout → "
        "форма доставки → фінальне повідомлення."
    )
    @pytest.mark.e2e
    @pytest.mark.smoke
    def test_full_buying_process(self, login_page, inventory_page,
                                 cart_page, checkout_page, customer):
        product = Products.BACKPACK

        with allure.step("1. Вхід успішним користувачем"):
            login_page.open()
            login_page.login(Users.STANDARD, Users.PASSWORD)
            assert inventory_page.is_opened(), "Каталог не відкрився"

        with allure.step(f"2. Додавання товару «{product}» до кошика"):
            inventory_page.add_product_to_cart(product)
            assert inventory_page.get_cart_count() == 1

        with allure.step("3. Перевірка, що товар є в кошику"):
            inventory_page.open_cart()
            assert cart_page.is_opened(), "Кошик не відкрився"
            assert cart_page.has_product(product), \
                f"Товару «{product}» немає в кошику"

        with allure.step("4. Перехід до оформлення (Checkout)"):
            cart_page.click_checkout()
            assert checkout_page.is_step_one_opened()

        with allure.step("5. Заповнення форми доставки"):
            checkout_page.fill_shipping_info(customer)
            checkout_page.click_continue()
            assert checkout_page.is_step_two_opened()
            assert product in checkout_page.get_overview_product_names()

        with allure.step("6. Завершення замовлення"):
            checkout_page.click_finish()
            assert checkout_page.get_complete_message() == \
                Messages.ORDER_COMPLETE
