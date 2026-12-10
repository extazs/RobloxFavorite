# Building the portable Windows EXE

The checked-in `RobloxFavoriteBot.spec` produces a single console EXE that uses
the Microsoft Edge installation already present on Windows (Chrome fallback).
It deliberately does not embed Chromium; the resulting file is about 75–80 MB.

## Requirements

- Windows 10/11 x64
- Python 3.10+ (64-bit)
- Build dependencies:

```powershell
python -m pip install -r requirements-dev.txt
```

## Build

```powershell
python -m PyInstaller --clean --noconfirm RobloxFavoriteBot.spec
```

Output: `dist\RobloxFavoriteBot.exe`.

Smoke tests:

```powershell
.\dist\RobloxFavoriteBot.exe --version
.\dist\RobloxFavoriteBot.exe --demo
.\dist\RobloxFavoriteBot.exe --self-test
```

`--self-test` launches Edge headless, checks the proxy URL parser, and opens
tkinter. It does not need an account.

## Automated build on GitHub

`.github/workflows/build-windows.yml` builds the EXE on a Windows runner when a
`v*` tag is pushed. It creates a GitHub Release with the EXE, portable ZIP, and
checksums. GitHub Release assets may be up to 2 GB; the repository itself stays
small and never contains the EXE.

```powershell
git tag v1.1.0
git push origin v1.1.0
```

Manual workflow runs are also available under **Actions → build-windows → Run
workflow**; the EXE is attached as a workflow artifact.

## Release ZIP

Copy the EXE and the example files into a clean folder:

```text
RobloxFavoriteBot.exe
README-Windows.txt
AccountData.example.json
account_proxies.example.json
proxies.example.txt
```

Zip that folder and put it in `release/`. Never include personal
`AccountData.json`, `proxies*.txt`, `logs/`, `reports/`, or `backups/`.

`release/` is ignored by git. Do not upload the EXE or ZIP as a repository file
through GitHub's web form: that form has a 25 MB per-file limit. Attach them to
a GitHub **Release** instead (release assets support up to 2 GB).

## Optional full build with Chromium

For machines without Edge/Chrome, copy `%LOCALAPPDATA%\ms-playwright` into the
folder next to the EXE (at runtime) or into the PyInstaller datas with:

```python
datas.append((r"C:\Users\<you>\AppData\Local\ms-playwright", "ms-playwright"))
```

The EXE already falls back to a bundled Chromium when `ms-playwright` exists
next to it or in PyInstaller's extraction folder. This adds roughly 450 MB and
makes startup slower because the one-file EXE must extract it on every launch;
prefer a one-folder build for that variant.

## Code signing

The release EXE is unsigned, so SmartScreen may warn. Sign it with an
Authenticode certificate before distributing widely:
`signtool sign /fd SHA256 /a /tr http://timestamp.digicert.com RobloxFavoriteBot.exe`.
