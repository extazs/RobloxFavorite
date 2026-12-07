"""Entry point for the Roblox Favorite Bot."""

from __future__ import annotations

import argparse
import asyncio

from src import ui
from src.app import App
from src.logger import get_logger

logger = get_logger("main")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Roblox Favorite Bot — interactive interface."
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="show the interface without running anything",
    )
    return parser.parse_args()


async def _run(args: argparse.Namespace) -> None:
    app = App()
    if args.demo:
        app.render_demo()
    else:
        await app.run()


def main() -> int:
    args = parse_args()
    try:
        asyncio.run(_run(args))
    except KeyboardInterrupt:
        ui.console.print()
        ui.warn("Stopped.")
    except EOFError:
        # Non-interactive input ended (for example, a closed terminal).
        ui.console.print()
        ui.warn("Input closed. See you.")
    except Exception as exc:  # noqa: BLE001
        # Never print the message: Playwright errors can include cookies.
        logger.warning("Fatal error: %s", type(exc).__name__)
        ui.error(f"Fatal error: {type(exc).__name__}.")
        ui.console.print(
            "  [dim]Details are in logs/automation.log. "
            "Cookies and passwords are never printed.[/]"
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
