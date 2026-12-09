@echo off
chcp 65001 >nul 2>&1
python "%~dp0fuly-harness" %*
if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Python not found or script failed.
    echo.
    echo Please make sure Python is installed and added to PATH.
    echo Download: https://www.python.org/downloads/
    echo.
    echo Or run directly with Python:
    echo   python "%~dp0fuly-harness" %*
)
