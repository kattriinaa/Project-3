#!/usr/bin/env python3
"""PostToolUse-хук: якість коду після кожної зміни Python-файлу агентом.

1. Запускає flake8 для зміненого файлу.
2. Шукає заборонені QA-патерни:
   - time.sleep() у UI-тестах і Page Objects;
   - implicitly_wait (у проєкті лише явні очікування);
   - локатори (By.*, find_element) безпосередньо в тестах;
   - тест без жодного assert.

exit 2 — знайдено проблеми: текст зі stderr передається агенту,
щоб він одразу виправив код.
Можна запускати й вручну: python lint_and_check.py <file.py>
"""
import ast
import json
import re
import subprocess
import sys
from pathlib import Path

# Windows-консоль за замовчуванням не UTF-8: без цього українські
# повідомлення хука перетворюються на \uXXXX.
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="replace")

SLEEP = re.compile(r"\btime\.sleep\s*\(|^\s*from\s+time\s+import\s+.*\bsleep\b",
                   re.MULTILINE)
IMPLICIT = re.compile(r"\bimplicitly_wait\s*\(\s*[1-9]")
LOCATOR_IN_TEST = re.compile(r"\bBy\.[A-Z_]+|\bfind_elements?\s*\(")


def norm(path):
    return path.replace("\\", "/")


def is_ui_code(path):
    p = norm(path)
    return "/pages/" in p or "/tests/ui/" in p or "/features/steps/" in p \
        or p.startswith(("pages/", "tests/ui/", "features/steps/"))


def is_test_file(path):
    return Path(path).name.startswith("test_") and "/tests/hooks/" not in norm(path)


def tests_without_assert(source):
    try:
        tree = ast.parse(source)
    except SyntaxError as error:
        return [f"синтаксична помилка: {error}"]
    missing = []
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
            has_check = any(
                isinstance(n, ast.Assert)
                or (isinstance(n, ast.Attribute) and n.attr == "raises")
                for n in ast.walk(node)
            )
            if not has_check:
                missing.append(node.name)
    return missing


def check_file(path):
    problems = []
    file = Path(path)
    if not file.exists() or file.suffix != ".py":
        return problems
    source = file.read_text(encoding="utf-8")

    result = subprocess.run(
        [sys.executable, "-m", "flake8", str(file)],
        capture_output=True, text=True,
        encoding="utf-8", errors="replace",
    )
    if result.stdout.strip():
        problems.append("flake8:\n" + result.stdout.strip())

    if is_ui_code(path):
        if SLEEP.search(source):
            problems.append("time.sleep() заборонено в UI-коді — "
                            "використовуйте WebDriverWait (методи BasePage).")
        if IMPLICIT.search(source):
            problems.append("implicitly_wait заборонено — лише явні очікування.")
    if is_test_file(path):
        if is_ui_code(path) and LOCATOR_IN_TEST.search(source):
            problems.append("Локатори в тесті — перенесіть їх у Page Object.")
        missing = tests_without_assert(source)
        if missing:
            problems.append("Тести без assert: " + ", ".join(missing))
    return problems


def main():
    if len(sys.argv) > 1:  # ручний запуск / pre-commit
        paths = sys.argv[1:]
    else:
        try:
            event = json.load(sys.stdin)
        except json.JSONDecodeError:
            return 0
        paths = [(event.get("tool_input") or {}).get("file_path", "")]

    failed = False
    for path in paths:
        problems = check_file(path)
        if problems:
            failed = True
            print(f"[lint_and_check] {path}:", file=sys.stderr)
            for problem in problems:
                print(f"  - {problem}", file=sys.stderr)
    return 2 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
