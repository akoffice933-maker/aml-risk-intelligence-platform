@echo off
chcp 65001 >nul 2>&1
echo ============================================
echo AML Telegram Bot
echo ============================================
echo.

cd /d "%~dp0\.."

echo Starting Telegram bot...
echo.

python telegram_bot\aml_telegram_bot.py

pause
