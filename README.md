# Roblox Favorite Bot

A Python + Playwright bot that logs into Roblox accounts and **favorites** a
given item. The favorite is placed by a **real click on the star** on the item
page; the API is used only as a fallback. It works through proxies, remembers a
route for every account, and can fall back to a direct connection.

Everything is controlled from an interactive terminal menu: banner, tables,
colored statuses, live progress, Roblox Account Manager import, and proxy
testing right inside the app.

## Features

* Accounts are read from `AccountData.json`:
  `username` / `login`, `password`, `cookie` (`.ROBLOSECURITY`), `proxy`.
* Account selection: `all`, `cookie`, `pass`, numbers `1,3,5`, range `2-4`.
* Session check: **VALID / INVALID / 2FA / UNKNOWN**.
  * `200` — VALID, `401/403` — INVALID, network/timeout — UNKNOWN.
* **A sticky proxy per account** (`account_proxies.json`) so an IP change does
  not kill the Roblox session.
* If a proxy does not respond, the bot retries and tries a direct connection;
  the working option is remembered.
* The favorite is placed by **clicking the star** (`#toggle-favorite`). If the
  page does not render through the proxy, the bot tries a direct connection,
  and only then the API fallback.
* Automatically accepts the **Updated Agreements** modal before and after the
  click.
* Retries on timeouts and `429 Too Many Requests`, with random delays.
* **Startup readiness check**: the app loads accounts, checks several cookie
  sessions itself (up to 12), and shows whether any of them work. If there are
  no accounts or no tested proxies, a panel with concrete actions is shown.
  A successful check is cached for an hour in `reports/readiness.json`;
  network errors are not cached.
* **Fast account checks**: cookie sessions are checked in parallel (up to 12 at
  once) over HTTP, without opening pages or waiting for the catalog. In tests,
  83 accounts are checked in about 10–30 seconds even with dead proxies; direct
  takes a few seconds. Password accounts log in through the browser, at most 3
  at a time.
* **Import `AccountData.json` from Roblox Account Manager**: automatically
  detects Windows DPAPI, plain JSON, and the new password-protected format;
  DPAPI requires the same Windows user. A backup is created before writing, and
  both "replace" and "merge" are supported. The chosen path is remembered in the
  local `ram_path.txt`.
* Strict proxy check: **3 attempts**, only a genuine `401` with a JSON body from
  Roblox; live tables and saving of stable proxies. Adding, testing, and
  assigning proxies are available directly in the app menu.
* Run reports in `reports/`, logs in `logs/automation.log` — without cookies or
  passwords.

## Installation

```powershell
git clone https://github.com/<username>/roblox-favorite-bot.git
cd roblox-favorite-bot
pip install -r requirements.txt
playwright install chromium
```

Python 3.10+ and Chromium for Playwright are required. If the folder is already
downloaded, just enter it: `cd roblox_favorite_bot`.

## First run

The repository contains no real accounts or proxies — only example files.

1. Copy `AccountData.example.json` to `AccountData.json` and fill in your
   accounts. Or import them from Roblox Account Manager through the menu.
2. Copy `proxies.example.txt` to `proxies.txt` and add your proxies. Proxies are
   optional: without them the bot works through direct.
3. Run `python main.py` or `start.bat`.

`AccountData.json`, real proxy lists, `account_proxies.json`, `backups/`,
`logs/`, and `reports/` are already in `.gitignore` and will not be committed.

## Startup check

Right after the banner, the app shows the current state and runs a quick check:

1. If `AccountData.json` is empty or missing, a panel with actions appears.
   When a RAM file is found nearby, it can be imported immediately without
   opening the menu.
2. If accounts exist, up to 12 cookie sessions are checked through direct —
   without opening Chromium. `VALID / INVALID / UNKNOWN` is shown, and the
   result is cached for an hour (`reports/readiness.json`).
3. If there are no tested proxies, the app explains the difference between
   `proxies.txt` and `proxies_working.txt` and offers to open the Proxy menu.
   If a working list exists, up to 8 of them are checked with one quick request:
   if none respond, a panel suggests the strict 3/3 test. Working through direct
   remains a valid mode.

The startup check is a quick sample. Before Favorite, selected cookie accounts
are checked in parallel over HTTP, and password accounts by logging in through
the browser. The cache contains no cookies or passwords — only usernames and
statuses of the checked accounts.

## Speed

* Checking 83 cookie accounts takes **about 10–30 seconds** depending on the
  routes, even when some assigned proxies do not respond; direct takes a few
  seconds.
* Cookie accounts do not open the catalog page during the check: the request
  goes to a lightweight authenticated-user endpoint.
* Star waiting is bounded: 15 seconds through a proxy and 30 seconds through
  direct. If the star does not appear, the API fallback starts immediately.
* Delays between accounts are reduced to 0.5–1 second per worker and remain
  random so runs do not look perfectly uniform.
* The favorite is placed by a real click, **2 accounts at a time** — roughly
  twice as fast as a strict queue, while still far from dozens of parallel
  clicks. Each account gets its own Chromium window, so windows may overlap.

## Running

Double-click `start.bat` or run:

```powershell
python main.py
```

Preview the interface without launching accounts or a browser:

```powershell
python main.py --demo
```

Windows Terminal is recommended for colors and borders. `start.bat` enables
UTF-8 so box-drawing characters and emoji render correctly.

## Menu

### 1. Run Favorite

1. Paste an item link, for example
   `https://www.roblox.com/catalog/18112476810/Item-Name`.
2. Select accounts: `all`, `cookie`, `pass`, numbers, or a range.
3. The bot validates sessions in parallel (cookies over HTTP, passwords by
   logging in through the browser) and shows a live table. A Chromium window
   opens for Favorite.
4. After confirmation, the real star click begins.
5. At the end: a `SUCCESS / FAILED` summary, method (`UI` or `API`), route,
   reason, and the report file.

The browser opens visibly: Roblox blocks headless mode. Do not close the
Chromium window while the bot is working.

### 2. Proxies

* **Add** — paste a list manually (`ip:port`, `http://ip:port`,
  `socks5://...`) or choose a txt file. New proxies are appended to
  `proxies.txt`.
* **Test candidates** — a strict test of all proxies from `proxies.txt` plus the
  current working ones. 3 attempts per proxy, 40 threads, 8-second timeout.
  Only a `401` with a genuine Roblox JSON body counts as stable.
* **Re-test working** — a strict test of only the current list (3 attempts),
  without adding candidates.
* **Last report** — a table from `proxy_report.tsv`.

During the test, progress, counters, and newly found stable proxies are shown.
After the test:

* stable proxies are saved to `proxies_working.txt`;
* the full report is written to `proxy_report.tsv` and `proxy_report.txt`;
* the previous list is saved to `backups/`;
* the new proxies can be assigned to accounts immediately.

### 3. Import from RAM

The app detects and decrypts Roblox Account Manager's `AccountData.json`
automatically:

* **DPAPI (Windows)** — the standard RAM format. Works only under the same
  Windows user that created the file.
* **Plain JSON** — if encryption is disabled in RAM.
* **Password-protected RAM JSON** — the app does not ask for the master
  password. Open RAM, enter the password, choose **Default Encryption** (no
  password), save the file, and retry the import.

If an encrypted RAM file already sits at the bot's `AccountData.json` path, the
app detects this at startup and offers an import instead of showing a confusing
read error.

Before decryption, the format and size of the file are shown. If an `.exe`,
`.ini`, or damaged file is selected, a clear error is displayed instead of a
silent failure. After a successful import, the path is saved to the local
`ram_path.txt`, so the next run offers the right file immediately.

You can replace the current `AccountData.json` or merge: matching accounts are
updated, new ones are added, and assigned proxies are preserved. A backup is
created in `backups/` before writing.

The RAM file is searched automatically: the `RAM_ACCOUNT_FILE` environment
variable, the local `ram_path.txt`, `RAM/AccountData.json` next to the bot, user
folders (`Desktop`, `Downloads`, `Documents`), and standard RAM directories. If
nothing is found, the path can be chosen manually or through the file browser
(`F`). `ram_path.txt` is listed in `.gitignore`.

### 4. Accounts

A table of all accounts: cookie/password, assigned route, and the status from the
last check in this session.

### 5. Last run

A summary of the last Favorite run and the path to its report.

## Accounts

Copy `AccountData.example.json` to `AccountData.json` (it is in `.gitignore`)
and replace the values with your own:

```json
[
  {
    "username": "player_one",
    "login": "player_one",
    "password": "SecurePass123!",
    "cookie": null,
    "proxy": null
  },
  {
    "username": "player_two",
    "login": "player_two",
    "password": "",
    "cookie": "__ROBLOSECURITY_session_token_here__",
    "proxy": null
  }
]
```

`cookie` and `password` are secrets. Do not share `AccountData.json` or the
`backups/` folder with anyone.

## Proxies and routes

* `proxies.txt` — all candidates, one per line. Start from
  `proxies.example.txt`; the real file is in `.gitignore`.
* `proxies_working.txt` — tested proxies used by the bot.
* `account_proxies.json` — assignments: `"username": "http://ip:port"` or
  `"direct"`. Created automatically; you can edit it by hand using
  `account_proxies.example.json` as a template.
* `proxy_report.tsv` / `proxy_report.txt` — results of the last check.

How the connection is chosen:

1. An account has an assigned proxy (or `direct`).
2. Favorite first clicks the star through the assigned connection.
3. If the page does not render, the same click is tried through the opposite
   connection (proxy ↔ direct).
4. If the UI fails on both, the API fallback is used.
5. The working option is saved to `account_proxies.json` for future runs.

The session does not "jump" across dozens of IPs (Roblox may log the account out
because of that), but with a dead proxy the bot does not get stuck and still
tries to click the star.

## Command line

The app is the main way to work, but the older scripts remain:

```powershell
# Strict check of all proxies from proxies.txt
python test_proxies.py

# Check a specific file
python test_proxies_stable.py --file proxies_new.txt --out proxies_working.txt

# Import RAM without the UI
python import_ram_accounts.py "D:\path\AccountData.json" --merge
```

`test_proxies.py` and `test_proxies_stable.py` use the same logic as the Proxy
menu: 3 attempts, a strict Roblox `401`, reports, and a backup.

## Important notes

* `401/403` from the API means the session is invalid (expired/blocked). The
  account is marked `INVALID` and skipped.
* `UNKNOWN` means Roblox could not be reached through either a proxy or direct.
  Run again later or refresh the proxy list.
* The Roblox catalog page loads 100+ JS scripts. Directly it renders in
  10–60 seconds; through a proxy it often hangs. The bot waits up to 15 seconds
  for the star through a proxy and up to 30 seconds directly, then tries the same
  click on the other route, and only then the API fallback.
* If Roblox shows the **Updated Agreements** modal, the bot clicks **I Agree**
  itself and only then clicks the star. If the modal appears after the click, the
  bot accepts it and repeats the click.
* `429` means too many requests. The bot waits and retries; do not run several
  copies at once.
* `404` on the item page means the item was deleted or is unavailable. The bot
  detects it immediately (without waiting for the star) and does not waste time
  on the API. The link must point to a catalog item: images and T-Shirt Images
  (`AssetTypeId 1`) have no page with a star, even if the API knows about them.
* RAM import through DPAPI does not work if the file was created by another
  Windows user or on another machine: DPAPI is bound to the user. For
  password-protected RAM files, disable the password in RAM first (Default
  Encryption).
* `AccountData.json` contains cookies and passwords. Do not commit or share it.
* Use it only on your own accounts and follow the Roblox rules.

## Structure

```
roblox_favorite_bot/
├── main.py                        # Entry point
├── start.bat                      # Double-click launcher (UTF-8)
├── requirements.txt
├── README.md
├── .gitignore                     # Secrets and runtime files stay out of git
├── AccountData.example.json       # Example; copy to AccountData.json
├── account_proxies.example.json   # Example route assignments
├── proxies.example.txt            # Example proxy list
├── test_proxies.py                # CLI wrapper for the strict test
├── test_proxies_stable.py         # Strict test from the command line
├── import_ram_accounts.py         # CLI import from RAM
├── AccountData.json               # Created by you (secret, in .gitignore)
├── account_proxies.json           # Created automatically (in .gitignore)
├── proxies.txt                    # Your candidates (in .gitignore)
├── proxies_working.txt            # Tested proxies (in .gitignore)
├── proxy_report.tsv/.txt          # Test report (in .gitignore)
├── ram_path.txt                   # Local RAM path (in .gitignore)
├── backups/                       # Created at runtime (in .gitignore)
├── reports/                       # Run reports (in .gitignore)
├── logs/                          # automation.log (in .gitignore)
└── src/
    ├── config.py                  # URLs, selectors, timeouts, paths
    ├── logger.py                  # Rich logs + file
    ├── ui.py                      # Banner, tables, menus, live progress
    ├── app.py                     # Menu workflows
    ├── accounts.py                # Account loading and selection
    ├── browser.py                 # Playwright browser/context
    ├── automation.py              # Stealth, validation, login, UI click
    ├── runner.py                  # Session check + UI-first Favorite
    ├── favorites.py               # Favorite via API + CSRF
    ├── proxies.py                 # Proxies, assignments, fallback
    ├── proxy_tester.py            # Strict proxy test for UI and CLI
    ├── readiness.py               # Fast session check at startup
    └── ram_import.py              # DPAPI/JSON decryption and RAM import
```

## Publishing on GitHub

The clean folder contains no secrets: only sources, README, and example files.
Real accounts, proxies, backups, logs, and reports are excluded through
`.gitignore`.

```powershell
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/<username>/<repo>.git
git push -u origin main
```

Before the first `git push`, check `git status`: the list must not contain
`AccountData.json`, `proxies.txt`, `proxies_working.txt`, `account_proxies.json`,
the `backups/`, `logs/`, `reports/` folders, or `proxy_report.*` files.
