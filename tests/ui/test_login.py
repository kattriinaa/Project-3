"""Тести сторінки входу."""
import allure
import pytest

from utils.config import Messages, Users
from utils.data_generator import random_password


@allure.epic("TechStore")
@allure.feature("Авторизація")
class TestLogin:

    @allure.story("Успішний вхід")
    @allure.title("Вхід зареєстрованим користувачем відкриває каталог")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.smoke
    def test_successful_login(self, login_page, inventory_page):
        login_page.open()
        login_page.login(Users.STANDARD, Users.PASSWORD)
        assert inventory_page.is_opened(), "Каталог не відкрився"

    @allure.story("Невдалий вхід")
    @allure.title("Заблокований користувач не може увійти")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.regression
    def test_locked_out_user_cannot_login(self, login_page):
        login_page.open()
        login_page.login(Users.LOCKED_OUT, Users.PASSWORD)
        assert Messages.LOCKED_OUT in login_page.get_error_message()

    @allure.story("Невдалий вхід")
    @allure.title("Вхід з неправильним паролем показує помилку")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.regression
    def test_login_with_wrong_password(self, login_page):
        login_page.open()
        login_page.login(Users.STANDARD, random_password())
        assert Messages.WRONG_CREDENTIALS in login_page.get_error_message()

    @allure.story("Валідація форми")
    @allure.title("Вхід без логіна показує помилку «Username is required»")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    def test_login_with_empty_username(self, login_page):
        login_page.open()
        login_page.enter_password(Users.PASSWORD)
        login_page.click_login()
        assert Messages.USERNAME_REQUIRED in login_page.get_error_message()
