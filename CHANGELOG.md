# Changelog

## 1.1.0 — 2026-12-08

* Portable Windows EXE that uses installed Edge/Chrome instead of bundling
  Chromium.
* Fixed false 2FA detection caused by words in the page HTML.
* Fixed `409 Conflict` handling: an already-favorited item is success.
* Added password login after a rejected cookie.
* Added strict proxy parsing for `user:pass@host:port`.
* Added startup readiness checks with a short-lived cache.
* Kept cookies, passwords, and proxy credentials out of logs and run reports.
* Added tests, GitHub Actions, and release documentation.
* Added a source-only GitHub archive under 25 MB; the portable EXE is published
  as a Release asset instead of being committed to the repository.
* Polished the terminal UI: gradient header, accent pills, metric markers,
  status badges, menu key badges, and a cleaner progress bar.
* Added **Check accounts & clean** (menu 2): shows WORKING / NOT WORKING /
  NEEDS ATTENTION, keeps VALID accounts, and removes confirmed INVALID
  accounts with a backup. 2FA and UNKNOWN are kept for retry.
* Added `PROXIES.ru.md` with free vs paid proxy guidance.
