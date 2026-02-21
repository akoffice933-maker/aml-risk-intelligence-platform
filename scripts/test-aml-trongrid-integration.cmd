@echo off
chcp 65001 >nul 2>&1
echo ============================================
echo AML TronGrid Integration Test
echo ============================================
echo.

cd /d "%~dp0\.."

if "%1"=="" (
    echo Testing with default address (Binance hot wallet)...
    echo Usage: test-aml-trongrid-integration.cmd [TRON_ADDRESS]
    echo.
    python scripts\test-aml-trongrid-integration.py
) else (
    echo Testing with address: %1
    echo.
    python scripts\test-aml-trongrid-integration.py %1
)

echo.
echo ============================================
echo Test completed
echo ============================================
pause
