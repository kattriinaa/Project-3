"""Кроки сценаріїв входу. Локаторів тут немає — лише методи Page Object."""
from behave import given, then, when


@given("the login page is opened")
def step_open_login(context):
    context.login_page.open()


@when('the user logs in as "{username}" with password "{password}"')
def step_login(context, username, password):
    context.login_page.login(username, password)


@when('the user logs in as "" with password "{password}"')
def step_login_without_username(context, password):
    context.login_page.enter_password(password)
    context.login_page.click_login()


@then("the products catalog is displayed")
def step_catalog_displayed(context):
    assert context.inventory_page.is_opened(), "Каталог не відкрився"


@then('the login error contains "{message}"')
def step_error_contains(context, message):
    error = context.login_page.get_error_message()
    assert message in error, f"Очікували «{message}», отримали «{error}»"
