"""Entry point for the Roblox Favorite Bot."""

from __future__ import annotations

import argparse
import asyncio
import os
import sys
from pathlib import Path


def _configure_frozen_browser() -> None:
    """Point Playwright at the Chromium copy shipped with the EXE build."""
    if not getattr(sys, "frozen", False):
        return
    exe_dir = Path(sys.executable).resolve().parent
    candidates = [exe_dir / "ms-playwright"]
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        candidates.append(Path(meipass) / "ms-playwright")
    for candidate in candidates:
        if candidate.is_dir():
            os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", str(candidate))
            return


_configure_frozen_browser()

from src import ui
from src.app import App
from src.config import APP_VERSION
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
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="check the browser, proxy parser, and tkinter dialogs, then exit",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {APP_VERSION}",
    )
    return parser.parse_args()


async def _self_test() -> None:
    from src.automation import prepare_page
    from src.browser import BrowserManager
    from src.proxy_utils import proxy_options, redact_proxy

    print(f"Executable: {sys.executable}")
    print(f"Version: {APP_VERSION}")
    print(
        "Browsers: "
        + os.environ.get("PLAYWRIGHT_BROWSERS_PATH", "system default")
    )
    tk_status = "OK"
    try:
        import tkinter as tk

        root = tk.Tk()
        root.withdraw()
        root.destroy()
    except Exception as exc:  # noqa: BLE001
        tk_status = f"FAILED: {type(exc).__name__}"
    print(f"Tk file dialogs: {tk_status}")
    parsed = proxy_options("user:pass@127.0.0.1:8080")
    if (
        parsed
        and parsed.get("username") == "user"
        and parsed.get("password") == "pass"
        and parsed.get("server") == "http://127.0.0.1:8080"
        and redact_proxy("http://user:pass@127.0.0.1:8080")
        == "http://127.0.0.1:8080"
    ):
        ui.success("Proxy parser self-test: OK")
    else:
        raise RuntimeError("Proxy parser self-test failed")
    manager = BrowserManager(headless=True)
    try:
        await manager.start()
        context = await manager.new_context()
        try:
            page = await context.new_page()
            await prepare_page(page)
            await page.goto("about:blank")
            ui.success("Browser self-test: OK")
        finally:
            await context.close()
    finally:
        await manager.close()


async def _run(args: argparse.Namespace) -> None:
    if args.self_test:
        await _self_test()
        return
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
