#!/usr/bin/env python3
"""Stop-хук / pre-commit: верифікація перед завершенням задачі.

Знаходить змінені й нові файли (git), після чого:
  - змінені тести pytest запускає через pytest;
  - змінені .feature-файли перевіряє через behave --dry-run;
  - для змінених Page Objects / utils запускає збір усіх тестів
    (pytest --collect-only), щоб виявити зламані імпорти.

Якщо перевірка не пройшла — exit 2: агент не може завершити задачу
і отримує вивід помилки. Захист від нескінченного циклу: якщо
Claude Code передає stop_hook_active=true, хук не блокує повторно.

Ручний запуск: python run_affected_tests.py [--staged]
UI-тести за замовчуванням не запускаються в хуку (потрібен браузер
і мережа) — лише збираються; увімкнути: RUN_UI_IN_HOOK=1.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

# Windows-консоль за замовчуванням не UTF-8: без цього українські
# повідомлення хука перетворюються на \uXXXX.
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(os.getenv("CLAUDE_PROJECT_DIR", Path(__file__).resolve().parents[2]))


def run(cmd):
    result = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True,
                            encoding="utf-8", errors="replace")
    return result.returncode, (result.stdout + result.stderr).strip()


def changed_files(staged):
    cmd = ["git", "diff", "--name-only", "--diff-filter=ACMR"]
    if staged:
        cmd.append("--cached")
    else:
        cmd.append("HEAD")
    code, out = run(cmd)
    files = out.splitlines() if code == 0 else []
    if not staged:
        _, untracked = run(["git", "ls-files", "--others", "--exclude-standard"])
        files += untracked.splitlines()
    return sorted({f.replace("\\", "/") for f in files if f.strip()})


def main():
    staged = "--staged" in sys.argv
    event = {}
    if not staged and not sys.stdin.isatty():
        try:
            event = json.load(sys.stdin)
        except (json.JSONDecodeError, ValueError):
            event = {}
    if event.get("stop_hook_active"):
        return 0

    files = changed_files(staged)
    tests = [f for f in files if f.startswith("tests/")
             and Path(f).name.startswith("test_") and f.endswith(".py")
             and (ROOT / f).exists()]
    features = [f for f in files if f.endswith(".feature")]
    code_changed = any(f.startswith(("pages/", "utils/", "features/steps/"))
                       or f == "conftest.py" for f in files)

    if not (tests or features or code_changed):
        return 0

    report = []
    failed = False
    py = sys.executable

    if code_changed or tests:
        code, out = run([py, "-m", "pytest", "--collect-only", "-q",
                         "-p", "no:cacheprovider"])
        if code != 0:
            failed = True
            report.append("pytest --collect-only:\n" + out[-3000:])

    runnable = [t for t in tests if os.getenv("RUN_UI_IN_HOOK") == "1"
                or not t.startswith("tests/ui/")]
    if runnable:
        code, out = run([py, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                         *runnable])
        if code != 0:
            failed = True
            report.append("pytest " + " ".join(runnable) + ":\n" + out[-3000:])

    if features:
        code, out = run([py, "-m", "behave", "--dry-run", "--no-summary", "--no-color",
                         "--format", "progress", *features])
        if code != 0 or "undefined" in out.lower():
            failed = True
            report.append("behave --dry-run:\n" + out[-3000:])

    if failed:
        print("[run_affected_tests] Верифікація НЕ пройдена. "
              "Виправте помилки, перш ніж завершувати задачу.\n\n"
              + "\n\n".join(report), file=sys.stderr)
        return 2
    print(f"[run_affected_tests] OK: тести {runnable or '-'}, "
          f"feature {features or '-'}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
