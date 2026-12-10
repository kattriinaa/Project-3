# AI_WORKFLOW_DEMO — докази роботи ШІ-системи

Тут зафіксовано, як налаштовані в репозиторії команди, скіли, субагенти й хуки
використовувалися для створення та перевірки тестів. Повні артефакти лежать у `docs/demo/`.

| # | Що демонструємо | Інструмент | Артефакт |
|---|---|---|---|
| 1 | Генерація API-тестів | `/gen-test` + скіл `test-design` | `tests/api/test_posts_api.py` |
| 2 | Генерація BDD-сценаріїв | скіл `bdd-gherkin` | `features/login.feature`, `features/steps/login_steps.py` |
| 3 | Тест-дизайн форми доставки | скіл `test-design` | `docs/demo/test-design-checkout.md` |
| 4 | QA-рев'ю і рефакторинг тестів | `/review-qa` → субагент `qa-reviewer` | `docs/demo/review-qa-test_inventory.md` |
| 5 | Тріаж реального падіння + баг-репорт Jira | `/analyze-fail` + скіл `failure-triage` | `docs/demo/triage-attributeerror.md` |
| 6 | Блокування секрету і небезпечної команди | хук `block_secrets.py` (PreToolUse) | `docs/demo/hook-block-secrets.log` |
| 7 | Виявлення `time.sleep`, локаторів у тесті, тесту без assert | хук `lint_and_check.py` (PostToolUse) | `docs/demo/hook-lint-and-check.log` |
| 8 | Заборона завершити задачу з невизначеними кроками BDD | хук `run_affected_tests.py` (Stop) | `docs/demo/hook-stop-verification.log` |

---

## 1. Виклик команди `/gen-test` і результат

**Виклик:**
```
/gen-test api: CRUD для /posts (JSONPlaceholder), позитивні й негативні сценарії
```

**Що зробив агент за сценарієм команди (`.claude/commands/gen-test.md`):**
1. Визначив тип — API; прочитав `.claude/rules/api-requests.md` і `reporting-logging.md`.
2. Скілом `test-design` виділив класи еквівалентності для `id`
   (валідні 1–100; невалідні 0, > 100) і граничні значення `0 | 1 | 100 | 101`.
3. Створив клієнт `utils/api_client.py` (таймаут, логування, крок Allure, токен лише з `API_TOKEN`),
   фікстури `api` і `new_post` (унікальні дані для кожного тесту) і тести.
4. Після запису хук `lint_and_check.py` перевірив файл — зауважень немає.

**Відповідь команди:**
```
✅ Створено: utils/api_client.py, tests/api/conftest.py, tests/api/test_posts_api.py
Тип: API · Тестів: 7 (з них параметризованих варіантів: 11)
Техніки тест-дизайну: класи еквівалентності (id 1–100 / поза діапазоном), граничні значення (0, 1, 100, 101)
Покриття: позитивні — GET список, GET за id, POST, PUT, DELETE, фільтр userId;
          негативні — GET неіснуючого поста → 404 (0, 101, 99999)
Запуск: pytest tests/api -v
```

## 2. BDD-сценарії скілом `bdd-gherkin`
Вимога «Зареєстрований користувач входить і бачить каталог; заблокований отримує повідомлення;
при неправильних даних показується помилка» перетворена на `features/login.feature`:
`Background` (відкриття сторінки), основний сценарій `@smoke` і `Scenario Outline` на 3 негативні
випадки. Кроки перевикористовують `LoginPage` / `InventoryPage` — без локаторів.
Перевірка: `behave --dry-run features` → `4 untested scenarios, 0 undefined steps`.

## 3. Результат тест-дизайну (скіл `test-design`)
Для вимоги до форми доставки застосовано **3 техніки** — класи еквівалентності (9 класів),
граничні значення (довжина імені 1/2/3 і 29/30/31, індекс 4/5/6) і таблицю рішень (5 правил).
Результат — 12 тест-кейсів із пріоритетами й позначкою автоматизації, а також 2 питання до аналітика.
Див. `docs/demo/test-design-checkout.md`.

**Застосування в коді:** правила R2–R4 таблиці рішень автоматизовано одним параметризованим тестом
`tests/ui/test_checkout.py::test_checkout_requires_field[first_name|last_name|postal_code]`
(раніше перевірялося лише ім'я).

## 4. `/review-qa` і рефакторинг
`/review-qa tests/ui/test_inventory.py` → субагент `qa-reviewer` (інструменти лише Read/Grep/Glob)
знайшов 2 важливі зауваження: перевірено лише 2 з 4 опцій сортування, слабка перевірка після
видалення. За його diff тести сортування замінено одним
`test_sort_products[az|za|lohi|hilo]`. Повний звіт: `docs/demo/review-qa-test_inventory.md`.

## 5. Баг-репорт / тріаж (`/analyze-fail` + `failure-triage`)
Вхід — **справжній лог** першого запуску (3 failed, 9 passed):
`AttributeError: 'str' object has no attribute 'first_name'`.
Класифікація — **проблема автотесту, висока впевненість**: падають рівно ті 3 тести,
що викликають `fill_shipping_info`, а причина — шаблон `{customer.first_name}` у `@allure.step`.
Сформовано diff виправлення і баг-репорт Jira (Severity Major, Priority High).
Після виправлення — **12 passed**. Щоб помилка не повторилася, у `.claude/rules/reporting-logging.md`
додано відповідне правило. Див. `docs/demo/triage-attributeerror.md`.

## 6–8. Спрацювання хуків
Хуки отримують від Claude Code JSON події у stdin; код виходу `2` блокує дію, а stderr
повертається агенту. Логи нижче отримано, передавши хукам ті самі події, які надсилає Claude Code.

**PreToolUse — `block_secrets.py`** (`docs/demo/hook-block-secrets.log`):
```
[block_secrets] ЗАБЛОКОВАНО запис у tests/api/test_users_api.py: знайдено можливі секрети:
GitHub token. Зберігайте секрети у змінних середовища (os.getenv) або у файлі .env ...
exit code: 2
[block_secrets] ЗАБЛОКОВАНО небезпечну команду (примусовий push): git push --force origin main
exit code: 2
```

**PostToolUse — `lint_and_check.py`** (`docs/demo/hook-lint-and-check.log`):
```
[lint_and_check] tests/ui/test_sort_demo.py:
  - time.sleep() заборонено в UI-коді — використовуйте WebDriverWait (методи BasePage).
  - Локатори в тесті — перенесіть їх у Page Object.
  - Тести без assert: test_sort_price
exit code: 2
```

**Stop — `run_affected_tests.py`** (`docs/demo/hook-stop-verification.log`):
агент додав `features/checkout.feature` з кроками, яких немає в `features/steps/`, і спробував
завершити задачу:
```
[run_affected_tests] Верифікація НЕ пройдена. Виправте помилки, перш ніж завершувати задачу.
behave --dry-run: ... You can implement step definitions for undefined steps with these snippets:
@when(u'the user adds "Sauce Labs Backpack" to the cart') ...
exit code: 2
```

**Автоматичні тести хуків:** `pytest tests/hooks` → **13 passed**. Перевіряють блокування
4 видів секретів, 4 небезпечних команд, виявлення `time.sleep`, тесту без assert і помилок flake8,
а також що чистий код проходить.

**Pre-commit:** `pre-commit run --all-files` → `Блокування секретів у коді … Passed`,
`flake8 + заборонені QA-патерни … Passed`.
