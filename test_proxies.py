"""Find proxies that can reach Roblox and save the stable ones.

This is a thin wrapper around ``test_proxies_stable.py``: it screens every
proxy in ``proxies.txt`` (3 attempts each, strict Roblox 401 check) and writes
the survivors to ``proxies_working.txt``, which the bot loads automatically.

Usage:
    python test_proxies.py
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def main() -> int:
    command = [
        sys.executable,
        str(BASE_DIR / "test_proxies_stable.py"),
        "--file",
        "proxies.txt",
        "--out",
        "proxies_working.txt",
        "--report",
        "proxy_report.tsv",
    ]
    print("Running strict stability test on proxies.txt...\n", flush=True)
    return subprocess.call(command, cwd=BASE_DIR)


if __name__ == "__main__":
    raise SystemExit(main())
