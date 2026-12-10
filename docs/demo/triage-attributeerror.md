# Тріаж падіння: `AttributeError: 'str' object has no attribute 'first_name'`

> Результат команди **`/analyze-fail`** + скіл **`failure-triage`**.
> Вхід — справжній лог першого запуску фреймворку (Проєкт №2, 10.12.2026, Windows 11, Python 3.12.6):
> `3 failed, 9 passed in 123.28s`.

## Вхідний лог (скорочено)
```
tests/test_buying_process.py:45:
>           checkout_page.fill_shipping_info(customer)
E           AttributeError: 'str' object has no attribute 'first_name'

FAILED tests/test_buying_process.py::TestBuyingProcess::test_full_buying_process
FAILED tests/test_checkout.py::TestCheckout::test_checkout_requires_first_name
FAILED tests/test_checkout.py::TestCheckout::test_order_total_is_calculated_correctly
```

## Тріаж: 3 тести, що викликають `fill_shipping_info`
**Помилка:** `AttributeError: 'str' object has no attribute 'first_name'`
(виклик `pages/checkout_page.py::CheckoutPage.fill_shipping_info`)

**Класифікація:** 🛠 **Проблема автотесту** · впевненість: **висока**

**Доказ:**
1. Падають **рівно ті 3 тести**, що викликають `fill_shipping_info`; решта 9 тестів
   (зокрема з тими самими сторінками й логіном) зелені → продукт і середовище працюють.
2. Фікстура `customer` повертає об'єкт `Customer(first_name='Iryna', ...)` — це видно в
   параметрах тесту в лозі, тобто в тест передано правильний об'єкт.
3. Traceback вказує на рядок **виклику** методу, а не на код усередині нього → виняток
   виникає в декораторі. Над методом стоїть
   `@allure.step("... {customer.first_name} {customer.last_name} ...")`.
   allure-pytest перед форматуванням заголовка перетворює параметри на рядки (`repr`),
   тому `"{customer.first_name}".format(customer="Customer(...)")` → `AttributeError`.
4. Тип винятку (`AttributeError`) — з матриці «проблема автотесту»; помилка детермінована
   (не залежить від мережі чи часу).

## Рекомендація з виправлення
```diff
-    @allure.step("Користувач заповнює форму доставки: "
-                 "{customer.first_name} {customer.last_name}, "
-                 "{customer.postal_code}")
     def fill_shipping_info(self, customer: Customer) -> None:
-        self.type_text(self.FIRST_NAME_INPUT, customer.first_name)
+        with allure.step(
+            "Користувач заповнює форму доставки: "
+            f"ім'я «{customer.first_name}», "
+            f"прізвище «{customer.last_name}», "
+            f"індекс «{customer.postal_code}»"
+        ):
+            self.type_text(self.FIRST_NAME_INPUT, customer.first_name)
```
Перевірка після виправлення: `pytest` → **12 passed** (115 с).

**Профілактика:** у правило `.claude/rules/reporting-logging.md` додано пункт
«Не пиши `"{obj.attr}"` у `@allure.step`», тож агент більше не згенерує такий код.

---

## Баг-репорт (Jira, компонент «Autotests»)
**Summary:** [Autotests / CheckoutPage] `fill_shipping_info` падає з AttributeError через шаблон `{customer.first_name}` в `@allure.step`

**Environment:** Windows 11, Python 3.12.6, pytest 8.3.4, allure-pytest 2.13.5, Chrome; https://www.saucedemo.com/

**Severity:** Major — блокує 3 з 12 автотестів, зокрема критичний E2E-сценарій покупки (продукт не зачіпає)

**Priority:** High — без виправлення регресійний набір не може підтвердити основний бізнес-сценарій

**Preconditions:** встановлено залежності з `requirements.txt`

**Steps to Reproduce:**
1. Виконати `pytest tests/ui/test_buying_process.py -v`.
2. Дочекатися кроку «5. Заповнення форми доставки».

**Actual Result:** тест падає з `AttributeError: 'str' object has no attribute 'first_name'` до введення даних у форму.

**Expected Result:** форма заповнюється, у звіті Allure з'являється крок з ім'ям, прізвищем та індексом покупця, тест проходить.

**Attachments:** повний лог pytest, `tests/ui/test_buying_process.py:45`

**Classification:** Проблема автотесту (висока впевненість) · **Status:** Fixed
