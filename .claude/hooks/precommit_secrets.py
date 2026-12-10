#!/usr/bin/env python3
"""Адаптер block_secrets.py для pre-commit: перевіряє вміст файлів."""
import json
import subprocess
import sys
from pathlib import Path

# Windows-консоль за замовчуванням не UTF-8: без цього українські
# повідомлення хука перетворюються на \uXXXX.
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="replace")

HOOK = Path(__file__).with_name("block_secrets.py")


def main():
    failed = False
    for path in sys.argv[1:]:
        event = {
            "tool_name": "Write",
            "tool_input": {
                "file_path": path,
                "content": Path(path).read_text(encoding="utf-8"),
            },
        }
        result = subprocess.run([sys.executable, str(HOOK)],
                                input=json.dumps(event), text=True,
                                encoding="utf-8")
        failed = failed or result.returncode != 0
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
