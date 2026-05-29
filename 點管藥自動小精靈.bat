@echo off
cd /d "%~dp0"

py -3 environment_check.py --ensure
if errorlevel 1 (
    echo.
    echo Environment check failed. Please check the messages above.
    pause
    exit /b 1
)

py -3 Inventory_GUI.pyw
if errorlevel 1 (
    echo.
    echo Failed to start GUI. Please make sure Python 3 is installed.
    pause
)
