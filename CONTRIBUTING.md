# Contributing

Thanks for taking the time to improve the project.

## Local setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
```

For source runs, Playwright's bundled Chromium is optional because the app uses
the installed Microsoft Edge/Chrome. If you want the bundled browser as a
fallback:

```powershell
python -m playwright install chromium
```

## Checks

```powershell
python -m pytest -q
python -m compileall -q .
```

## Windows EXE

```powershell
python -m PyInstaller --clean --noconfirm RobloxFavoriteBot.spec
```

The executable is written to `dist\RobloxFavoriteBot.exe`. Release artifacts
are intentionally excluded from git; attach them to a GitHub Release instead.

## Pull requests

* Do not commit `AccountData.json`, proxies, reports, logs, or backups.
* Keep user-facing messages free of cookies, passwords, and proxy credentials.
* Add a test for behavior that can be tested without a live Roblox session.
* Keep the existing console UI and file format backwards compatible.
