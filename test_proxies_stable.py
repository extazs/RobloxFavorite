"""Command-line strict proxy test.

The interactive app has the same test built in (menu "Proxy"). This script is
kept for automation and for checking a specific file.

A proxy is considered working only when Roblox's authenticated-user endpoint
answers 401 with a genuine JSON error body. Each proxy is checked several times
in a row; only proxies that pass every attempt are saved.

Usage:
    python test_proxies_stable.py
    python test_proxies_stable.py --file proxies_unstable.txt --out proxies_recheck.txt
"""

from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

from src.config import (  # noqa: E402
    BACKUPS_DIR,
    PROXIES_WORKING_FILE,
    PROXY_REPORT_TXT,
)
from src.proxies import load_proxies  # noqa: E402
from src.proxy_tester import (  # noqa: E402
    DEFAULT_ATTEMPTS,
    DEFAULT_CONCURRENCY,
    save_proxy_outputs,
    test_proxies,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", action="append", default=None, help="proxy file (repeatable)")
    parser.add_argument("--out", default=None, help="where to save stable proxies")
    parser.add_argument("--report", default="proxy_report.tsv", help="TSV report path")
    parser.add_argument("--attempts", type=int, default=DEFAULT_ATTEMPTS)
    parser.add_argument("--concurrency", type=int, default=DEFAULT_CONCURRENCY)
    return parser.parse_args()


async def main() -> None:
    args = parse_args()

    if args.file:
        files = [BASE_DIR / name for name in args.file]
    else:
        files = [BASE_DIR / "proxies_new.txt", PROXIES_WORKING_FILE]

    proxies: list[str] = []
    for path in files:
        proxies.extend(load_proxies(path))
    proxies = list(dict.fromkeys(proxies))

    print(
        f"Testing {len(proxies)} proxies, {args.attempts} attempts each "
        "(strict Roblox 401)...\n",
        flush=True,
    )

    def on_result(result, done, total) -> None:
        if result.stable:
            latency = (result.latency or 0) * 1000
            print(
                f"STABLE  {result.proxy:<40} {latency:6.0f} ms",
                flush=True,
            )
        if done % 25 == 0:
            print(f"  ... checked {done}/{total}", flush=True)

    results = await test_proxies(
        proxies,
        attempts=args.attempts,
        concurrency=args.concurrency,
        timeout_ms=8000,
        on_result=on_result,
    )

    out_path = BASE_DIR / args.out if args.out else PROXIES_WORKING_FILE
    report_path = BASE_DIR / args.report
    paths = save_proxy_outputs(
        results,
        attempts=args.attempts,
        out_path=out_path,
        report_tsv=report_path,
        report_txt=PROXY_REPORT_TXT,
        backup_dir=BACKUPS_DIR,
    )

    stable = paths["stable"]
    print("\n" + "=" * 70)
    print(
        f"STABLE {args.attempts}/{args.attempts}: {len(stable)}   "
        f"unstable: {len(paths['unstable'])}   dead: {len(paths['dead'])}"
    )
    print("=" * 70)
    for result in stable:
        print(f"  {result.proxy:<40} {(result.latency or 0) * 1000:6.0f} ms")

    print(f"\nSaved {len(stable)} proxies to {out_path}")
    print(f"Report: {report_path}")
    print(f"Summary: {PROXY_REPORT_TXT}")
    if paths["backup"]:
        print(f"Previous list backed up to {paths['backup']}")


if __name__ == "__main__":
    asyncio.run(main())
