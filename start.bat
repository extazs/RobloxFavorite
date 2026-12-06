@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Roblox Favorite Bot

where python >nul 2>nul
if errorlevel 1 (
  echo Python was not found. Install Python 3.10+ and add it to PATH.
  pause
  exit /b 1
)

python main.py
echo.
pause
