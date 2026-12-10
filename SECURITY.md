# Security policy

## Never post secrets

`AccountData.json`, `proxies.txt`, `proxies_working.txt`, `account_proxies.json`,
`proxy_report.*`, backups, logs, and reports can contain Roblox cookies,
passwords, or proxy credentials. Do not attach them to issues or pull requests.

The program is designed to keep secrets out of its own logs and run reports,
but local configuration files are intentionally plain text. Restrict access to
the folder where the bot runs.

## Reporting a vulnerability

Open a private security advisory in the repository, or contact the maintainer
privately. Include only the minimum reproduction steps and redact all cookies,
passwords, proxy credentials, and account names.

## Scope

This is an unofficial automation tool and is not affiliated with Roblox
Corporation. Use it only with accounts you own and in accordance with Roblox's
terms.
