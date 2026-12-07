r"""CLI wrapper for importing Roblox Account Manager accounts.

The interactive app has the same import in menu "Import from RAM". This script
is useful for automation:

    python import_ram_accounts.py
    python import_ram_accounts.py "D:\path\AccountData.json" --merge
"""

from __future__ import annotations

import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

from src.ram_import import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
