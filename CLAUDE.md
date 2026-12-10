# CLAUDE.md — контекст репозиторію TechStore QA (AI-Native QA Repository)

Ти — QA-автоматизатор у команді TechStore. Цей файл завантажується в кожну сесію
агента: не проси користувача пояснювати архітектуру чи стандарти ще раз.

## Об'єкти тестування
- **UI:** навчальний магазин Swag Labs — https://www.saucedemo.com/
  (публічні тестові користувачі: `standard_user`, `locked_out_user`; пароль `secret_sauce`).
- **API:** JSONPlaceholder — https://jsonplaceholder.typicode.com (ресурси `/posts`, `/users`, `/comments`).

## Стек
Python 3.12 · Selenium 4 · requests · pytest 8 · allure-pytest · behave + allure-behave ·
flake8 · pre-commit · Docker · GitHub Actions / Jenkins.

## Структура
```
pages/            Page Objects (BasePage + сторінки). Усі локатори — тільки тут.
tests/ui/         UI-тести pytest (лише виклики Page Object)
tests/api/        API-тести (requests через utils/api_client.py)
tests/hooks/      тести детермінованих хуків агента
features/         BDD: *.feature (Gherkin) + steps/ + environment.py
utils/            config.py, data_generator.py, driver_factory.py, api_client.py
conftest.py       фікстури драйвера, сторінок, тестових даних, скріншот при падінні
.claude/          правила, скіли, команди, субагенти, хуки (див. нижче)
docs/demo/        артефакти, створені скілами (тест-дизайн, баг-репорти)
AI_WORKFLOW_DEMO.md  докази роботи ШІ-системи
```

## Команди
| Дія | Команда |
|---|---|
| Встановлення | `pip install -r requirements.txt` |
| Усі тести | `pytest` |
| Лише API / UI / хуки | `pytest tests/api` · `pytest tests/ui` · `pytest tests/hooks` |
| За маркером | `pytest -m smoke` · `pytest -m api` |
| UI з вікном браузера | `pytest tests/ui --headed` |
| BDD | `behave -f allure_behave.formatter:AllureFormatter -o reports/allure-results features` |
| Перевірка .feature без браузера | `behave --dry-run features` |
| Лінтер | `flake8 .` |
| Звіт Allure | `allure serve reports/allure-results` |
| Git-хуки | `pre-commit install` · `pre-commit run --all-files` |

## Глобальні обмеження (завжди)
1. **Жодних секретів у коді.** Токени, ключі, паролі — лише через `os.getenv` і `.env`
   (шаблон `.env.example`). Не читай і не виводь `.env`.
2. **Жодного `time.sleep()`** і `implicitly_wait` — лише явні очікування через методи `BasePage`.
3. **Локатори — лише в `pages/`.** Тести й BDD-кроки викликають методи Page Object.
4. Кожен тест має **assert**, **незалежний** від інших тестів і має зрозумілу назву
   `test_<що>_<очікування>` та `@allure.title` українською.
5. Код відповідає **PEP 8** (`flake8`, довжина рядка ≤ 99).
6. Не змінюй `.github/`, `Dockerfile`, `.claude/settings.json` без явного прохання.
7. Не роби `git push` і не комітить без підтвердження користувача.
8. Задача вважається виконаною лише після зеленої перевірки Stop-хука.

## Детальні правила (підвантажуються за шляхами файлів)
- `.claude/rules/ui-selenium-pom.md` — `pages/**`, `tests/ui/**`, `features/**`
- `.claude/rules/api-requests.md` — `tests/api/**`, `utils/api_client.py`
- `.claude/rules/reporting-logging.md` — `tests/**`, `conftest.py`, `features/**`

## ШІ-інструменти репозиторію
- **Скіли:** `test-design`, `failure-triage`, `bdd-gherkin` (`.claude/skills/`).
- **Команди:** `/gen-test`, `/review-qa`, `/analyze-fail` (`.claude/commands/`).
- **Субагенти:** `qa-reviewer` (лише читання), `test-writer` (запис + pytest) (`.claude/agents/`).
- **Хуки:** `block_secrets.py` (PreToolUse), `lint_and_check.py` (PostToolUse),
  `run_affected_tests.py` (Stop) — `.claude/settings.json`; ті самі перевірки в `.pre-commit-config.yaml`.
- **MCP:** `playwright` (інспекція DOM для локаторів), `github` (PR/issues) — `.mcp.json`.
