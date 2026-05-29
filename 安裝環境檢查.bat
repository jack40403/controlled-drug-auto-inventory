@echo off
cd /d "%~dp0"

py -3 environment_check.py --ensure
if errorlevel 1 (
    echo.
    echo Environment setup failed. Please check the messages above.
    pause
    exit /b 1
)

echo.
echo Environment setup completed.
pause
