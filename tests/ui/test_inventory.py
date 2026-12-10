"""Тести каталогу товарів: кошик і сортування."""
import allure
import pytest

from utils.config import Products


@allure.epic("TechStore")
@allure.feature("Каталог товарів")
class TestInventory:

    @allure.story("Кошик")
    @allure.title("Додавання двох товарів збільшує лічильник кошика до 2")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    def test_add_products_updates_cart_badge(self, logged_in):
        logged_in.add_product_to_cart(Products.BACKPACK)
        logged_in.add_product_to_cart(Products.BIKE_LIGHT)
        assert logged_in.get_cart_count() == 2

    @allure.story("Кошик")
    @allure.title("Видалення товару з каталогу очищує лічильник кошика")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    def test_remove_product_clears_cart_badge(self, logged_in):
        logged_in.add_product_to_cart(Products.BACKPACK)
        logged_in.remove_product_from_cart(Products.BACKPACK)
        assert logged_in.get_cart_count() == 0

    @allure.story("Сортування")
    @allure.title("Сортування «{option}» впорядковує товари")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    # Відрефакторено за результатами /review-qa: усі 4 опції замість двох
    @pytest.mark.parametrize("option, key, reverse", [
        ("az", "names", False),
        ("za", "names", True),
        ("lohi", "prices", False),
        ("hilo", "prices", True),
    ])
    def test_sort_products(self, logged_in, option, key, reverse):
        logged_in.sort_by(option)
        values = (logged_in.get_product_names() if key == "names"
                  else logged_in.get_product_prices())
        assert values == sorted(values, reverse=reverse), \
            f"Порядок «{option}» порушено: {values}"
