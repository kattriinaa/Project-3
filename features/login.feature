# language: en
# Згенеровано скілом bdd-gherkin з вимоги:
# «Зареєстрований користувач входить у магазин і бачить каталог;
#  заблокований користувач отримує повідомлення про блокування;
#  при неправильних даних показується помилка».
@ui @bdd
Feature: Вхід користувача в магазин Swag Labs
  As a customer of TechStore
  I want to log in with my credentials
  So that I can browse and buy products

  Background:
    Given the login page is opened

  @smoke
  Scenario: Successful login with a standard user
    When the user logs in as "standard_user" with password "secret_sauce"
    Then the products catalog is displayed

  Scenario Outline: Login is rejected with an error message
    When the user logs in as "<username>" with password "<password>"
    Then the login error contains "<message>"

    Examples: Invalid credentials
      | username        | password     | message                                  |
      | locked_out_user | secret_sauce | Sorry, this user has been locked out.    |
      | standard_user   | wrong_pass   | Username and password do not match       |
      |                 | secret_sauce | Username is required                     |
