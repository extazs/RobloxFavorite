# Публикация на GitHub и лимит 25 МБ

GitHub ограничивает **загрузку файлов через веб-форму репозитория** до
**25 МБ на файл**. Готовый EXE весит около **75 МБ**, поэтому его нельзя
загружать кнопкой **Add file → Upload files**. Это нормально: EXE публикуется
в **Releases**, где размер одного файла может достигать **2 ГБ**.

Итог:

- репозиторий — только исходники, документация и тесты: меньше **1 МБ**;
- `release/RobloxFavoriteBot.exe` и ZIP — вложения GitHub Release;
- `release/RobloxFavoriteBot-1.1.0-GitHub-source.zip` — чистый архив
  исходников примерно на **0,1 МБ**;
- `release/RobloxFavoriteBot-1.1.0-GitHub-update.zip` — тот же снимок для
  быстрого обновления репозитория.

Для загрузки через веб-интерфейс архив нужно **распаковать** и загружать
содержимое, а не сам ZIP-файл: GitHub не распаковывает архивы автоматически.
Если веб-форма не принимает папку целиком, используйте GitHub Desktop.

## Вариант 1 — GitHub Actions (рекомендуется)

В проекте уже есть `.github/workflows/build-windows.yml`. Он собирает EXE на
Windows-раннере и сам прикрепляет файлы к Release.

1. Загрузите исходники в репозиторий (без EXE).
2. Поставьте тег версии:

```powershell
git tag v1.1.0
git push origin v1.1.0
```

3. Откройте **Actions → build-windows**. После сборки появится GitHub Release
   с ZIP, EXE и `SHA256SUMS.txt`.

Если Git не установлен, загрузите `.github` вместе с остальными исходниками
через GitHub Desktop или веб-интерфейс (в Проводнике включите показ скрытых
файлов). После этого workflow можно запустить вручную:
**Actions → build-windows → Run workflow**.

## Вариант 2 — вручную через Releases

1. Загрузите в репозиторий только исходники.
2. Откройте **Releases → Draft a new release**.
3. Укажите тег, например `v1.1.0`.
4. Прикрепите:
   - `RobloxFavoriteBot-1.1.0-Windows.zip`
   - `RobloxFavoriteBot.exe`
   - `SHA256SUMS.txt`
   - `README-Windows.txt`
5. Нажмите **Publish release**.

Не добавляйте EXE в сам репозиторий: GitHub будет ругаться на лимит 25 МБ,
а история git раздуется.

## Что не должно попасть в репозиторий

`.gitignore` уже исключает:

- `AccountData.json`, `account_proxies.json`;
- `proxies.txt`, `proxies_working.txt`, `proxy_report.*`;
- `backups/`, `logs/`, `reports/`;
- `build/`, `dist/`, `release/`;
- кэши Python и виртуальные окружения.

Проверка перед загрузкой:

```powershell
Get-ChildItem -ErrorAction SilentlyContinue AccountData.json,account_proxies.json,proxies.txt,proxies_working.txt,proxy_report.txt
```

Команда не должна ничего вывести. Если файлы нашлись — не загружайте их.

## Проверка проекта

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

Тесты не открывают Roblox и не требуют аккаунта.
