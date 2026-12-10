# TechStore AI-Native QA Repository

Тестовий репозиторій із вбудованою ШІ-системою для Claude Code: агент знає архітектуру
й стандарти команди (`CLAUDE.md` + правила), має QA-скіли, slash-команди, субагентів,
MCP-сервери та детерміновані хуки-запобіжники.

**Об'єкти тестування:** UI — [Swag Labs](https://www.saucedemo.com/), API — [JSONPlaceholder](https://jsonplaceholder.typicode.com).
**Стек:** Python 3.12, Selenium 4, requests, pytest, behave, Allure, flake8, pre-commit, Docker, GitHub Actions, Jenkins.

## Структура
```text
qa-ai-project/
├── CLAUDE.md / AGENTS.md          # головний контекст репозиторію для агента
├── .mcp.json                      # MCP: playwright (DOM), github (без токенів)
├── .claude/
│   ├── settings.json              # права доступу + хуки PreToolUse / PostToolUse / Stop
│   ├── rules/                     # ui-selenium-pom · api-requests · reporting-logging
│   ├── skills/                    # test-design · failure-triage · bdd-gherkin
│   ├── commands/                  # /gen-test · /review-qa · /analyze-fail
│   ├── agents/                    # qa-reviewer (read-only) · test-writer (write + pytest)
│   └── hooks/                     # block_secrets · lint_and_check · run_affected_tests
├── .pre-commit-config.yaml        # ті самі перевірки як Git-хуки
├── pages/                         # Page Objects (BasePage + 4 сторінки)
├── tests/
│   ├── ui/                        # UI-тести (POM)
│   ├── api/                       # API-тести (requests)
│   └── hooks/                     # тести хуків агента
├── features/                      # BDD: .feature + steps + environment.py
├── utils/                         # config, data_generator, driver_factory, api_client
├── docs/demo/                     # артефакти скілів і логи хуків
├── AI_WORKFLOW_DEMO.md            # докази роботи системи
├── Dockerfile · Jenkinsfile · .github/workflows/tests.yml
└── requirements.txt
```

## Встановлення
```bash
python -m venv venv
venv\Scripts\activate          # Windows  (macOS/Linux: source venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env         # за потреби заповніть змінні (macOS/Linux: cp)
pre-commit install             # Git-хуки
```
Для звіту потрібен Allure CLI (`scoop install allure` / `brew install allure` / `npm i -g allure-commandline`).

## Запуск тестів
```bash
pytest                          # усі тести (UI headless + API + хуки)
pytest tests/api                # лише API
pytest tests/ui --headed        # UI з вікном браузера
pytest tests/hooks              # тести хуків (без мережі)
pytest -m smoke                 # smoke-набір
behave -f allure_behave.formatter:AllureFormatter -o reports/allure-results features   # BDD
behave --dry-run features       # перевірка .feature без браузера
flake8 .                        # стиль коду
```

## Звіт Allure
```bash
allure serve reports/allure-results
```

## ШІ-система

### Контекст і правила
`CLAUDE.md` описує структуру, команди, стек і 8 глобальних обмежень. Три файли правил у
`.claude/rules/` прив'язано до шляхів через `paths:` у frontmatter, тому вони підвантажуються лише
під час роботи з відповідними файлами:

| Правило | Шляхи | Суть |
|---|---|---|
| `ui-selenium-pom.md` | `pages/**`, `tests/ui/**`, `features/**` | POM, пріоритет CSS/XPath, без `time.sleep`, явні очікування |
| `api-requests.md` | `tests/api/**`, `utils/api_client.py` | requests через ApiClient, статус-коди, ізоляція даних, без токенів у коді |
| `reporting-logging.md` | `tests/**`, `conftest.py`, `pages/**` | `@allure.step`, фікстури pytest, рівні логування, назви тестів |

### Скіли (`.claude/skills/<назва>/SKILL.md`)
| Скіл | Активація | Результат |
|---|---|---|
| `test-design` | вимога → тест-кейси / чек-лист | класи еквівалентності, граничні значення, таблиця рішень, попарне тестування → таблиця тест-кейсів |
| `failure-triage` | traceback, лог CI, allure-results | класифікація (продукт / автотест / середовище) + виправлення або баг-репорт Jira |
| `bdd-gherkin` | BDD, Gherkin, behave | `.feature` + кроки на основі Page Object |

### Команди (`.claude/commands/`)
| Команда | Призначення |
|---|---|
| `/gen-test <api\|ui\|bdd>: <вимога>` | тест-дизайн → код тесту за правилами → параметризація → запуск |
| `/review-qa <шлях або PR>` | рев'ю субагентом `qa-reviewer` за чек-листом із 10 антипатернів |
| `/analyze-fail <лог або reports/allure-results>` | тріаж падіння → виправлення або баг-репорт |

### Хуки (`.claude/settings.json`)
| Подія | Скрипт | Що робить |
|---|---|---|
| `PreToolUse` (Write/Edit/MultiEdit/Bash) | `block_secrets.py` | блокує запис секретів (ключі GitHub/AWS/OpenAI, JWT, `password=`...) і небезпечні команди (`rm -rf /`, `git push --force`, `curl \| bash`, `cat .env`) |
| `PostToolUse` (Write/Edit/MultiEdit) | `lint_and_check.py` | flake8 + `time.sleep`/`implicitly_wait` в UI-коді, локатори в тестах, тести без assert |
| `Stop` | `run_affected_tests.py` | запускає змінені тести pytest, `behave --dry-run` для змінених `.feature`, збір тестів після зміни Page Object; не дає завершити задачу при помилці |

Ті самі скрипти запускаються як Git-хуки через `pre-commit` і в CI.

### Субагенти (`.claude/agents/`)
- **qa-reviewer** — інструменти лише `Read, Grep, Glob`: рев'ю без права змін.
- **test-writer** — `Read, Write, Edit, Bash`: пише тести в `tests/`, `pages/`, `features/` і запускає pytest/behave.

### MCP (`.mcp.json`)
- **playwright** (`@playwright/mcp`) — інспекція DOM у браузері для підбору стабільних локаторів.
- **github** — доступ до PR та issues для `/review-qa <PR>`. Токен береться зі змінної
  `GITHUB_PERSONAL_ACCESS_TOKEN`, у файлі його немає.

### CI/CD
GitHub Actions (`.github/workflows/tests.yml`): job **guardrails** (pre-commit: секрети + flake8 + антипатерни,
`behave --dry-run`, тести хуків) → job **tests** (API + UI + BDD, звіт Allure як артефакт).
Також є `Dockerfile` і `Jenkinsfile`.

## Докази роботи
Див. **[AI_WORKFLOW_DEMO.md](AI_WORKFLOW_DEMO.md)** і папку `docs/demo/`.
