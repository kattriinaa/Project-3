"""Хуки behave: браузер відкривається перед сценарієм і закривається після."""
import allure

from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage
from utils import config
from utils.driver_factory import create_driver


def before_scenario(context, scenario):
    headless = context.config.userdata.get(
        "headless", str(config.HEADLESS)).lower() == "true"
    context.driver = create_driver(config.BROWSER, headless)
    context.login_page = LoginPage(context.driver)
    context.inventory_page = InventoryPage(context.driver)


def after_step(context, step):
    if step.status == "failed":
        allure.attach(context.driver.get_screenshot_as_png(),
                      name=f"Скріншот: {step.name}",
                      attachment_type=allure.attachment_type.PNG)


def after_scenario(context, scenario):
    context.driver.quit()
