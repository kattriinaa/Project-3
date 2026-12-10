#!/usr/bin/env python3
"""PreToolUse-хук: захисний запобіжник (Security Guardrail).

1. Блокує запис можливих секретів (API-ключі, токени, паролі, приватні
   ключі) у файли через Write / Edit / MultiEdit.
2. Блокує небезпечні shell-команди агента (Bash).

Протокол Claude Code: JSON події надходить у stdin.
exit 0 — дію дозволено; exit 2 — дію заблоковано, текст зі stderr
повертається агенту як пояснення.
"""
import json
import re
import sys

# Windows-консоль за замовчуванням не UTF-8: без цього українські
# повідомлення хука перетворюються на \uXXXX.
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="replace")

# Публічні тестові облікові дані навчального сайту Swag Labs —
# вони опубліковані на самій сторінці входу і не є секретом.
ALLOWED_VALUES = {"secret_sauce"}

SECRET_PATTERNS = [
    ("AWS access key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("GitHub token", re.compile(r"gh[pousr]_[A-Za-z0-9]{36,}")),
    ("Slack token", re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}")),
    ("OpenAI/Anthropic key", re.compile(r"sk-(?:ant-)?[A-Za-z0-9_-]{20,}")),
    ("Google API key", re.compile(r"AIza[0-9A-Za-z_-]{35}")),
    ("JWT", re.compile(
        r"eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}")),
    ("Private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("Bearer token", re.compile(
        r"[\"']Bearer\s+[A-Za-z0-9._-]{16,}[\"']", re.IGNORECASE)),
]

# password = "...", api_key: '...', token="..." тощо
ASSIGNMENT = re.compile(
    r"(?i)\b(password|passwd|pwd|secret|api[_-]?key|access[_-]?key|"
    r"auth[_-]?token|token)\b\s*[:=]\s*[\"']([^\"'\s]{6,})[\"']"
)

DANGEROUS_COMMANDS = [
    ("рекурсивне видалення від кореня або домашньої папки",
     re.compile(r"\brm\s+-[a-zA-Z]*[rf][a-zA-Z]*\s+(/|~|\$HOME)(\s|$|/\*)")),
    ("примусовий push", re.compile(r"\bgit\s+push\b.*(--force|\s-f\b)")),
    ("скидання історії git", re.compile(r"\bgit\s+reset\s+--hard\b")),
    ("виконання скрипта з інтернету",
     re.compile(r"\b(curl|wget)\b[^|]*\|\s*(ba|z)?sh\b")),
    ("читання файлу секретів", re.compile(r"\b(cat|type|more)\s+\S*\.env\b")),
    ("зміна прав 777", re.compile(r"\bchmod\s+(-R\s+)?777\b")),
]


def texts_to_check(tool_name, tool_input):
    if tool_name == "Write":
        return [tool_input.get("content", "")]
    if tool_name == "Edit":
        return [tool_input.get("new_string", "")]
    if tool_name == "MultiEdit":
        return [e.get("new_string", "") for e in tool_input.get("edits", [])]
    return []


def find_secrets(text):
    problems = []
    for name, pattern in SECRET_PATTERNS:
        if pattern.search(text):
            problems.append(name)
    for match in ASSIGNMENT.finditer(text):
        value = match.group(2)
        if value in ALLOWED_VALUES or value.startswith(("os.", "${")):
            continue
        problems.append(f"значення змінної '{match.group(1)}' у коді")
    return problems


def main():
    try:
        event = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0
    tool_name = event.get("tool_name", "")
    tool_input = event.get("tool_input", {}) or {}

    if tool_name == "Bash":
        command = tool_input.get("command", "")
        for reason, pattern in DANGEROUS_COMMANDS:
            if pattern.search(command):
                print(f"[block_secrets] ЗАБЛОКОВАНО небезпечну команду "
                      f"({reason}): {command}", file=sys.stderr)
                return 2
        return 0

    path = tool_input.get("file_path", "")
    if path.replace("\\", "/").endswith((".env.example", ".md")):
        return 0  # шаблони змінних і документація
    problems = []
    for text in texts_to_check(tool_name, tool_input):
        problems.extend(find_secrets(text))
    if problems:
        print(
            f"[block_secrets] ЗАБЛОКОВАНО запис у {path}: знайдено можливі "
            f"секрети: {', '.join(sorted(set(problems)))}. "
            "Зберігайте секрети у змінних середовища (os.getenv) "
            "або у файлі .env, який не потрапляє в git.",
            file=sys.stderr,
        )
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
