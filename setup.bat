@echo off
chcp 65001 >nul
echo ====================================================================
echo   Flow-OneshotVDO (auto-make-short) — One-Click Windows Setup
echo ====================================================================
echo.
echo [1/4] Installing Python dependencies...
python -m pip install -r "%~dp0skills\auto-make-short\scripts\requirements.txt"
if errorlevel 1 (
    echo [ERROR] pip install failed. Make sure Python 3.10+ is installed and in PATH.
    pause
    exit /b 1
)
echo.
echo [2/4] Initializing studio folders, Thai fonts, 7 Mood BGMs & 16 SFX...
python "%~dp0skills\auto-make-short\scripts\init_studio.py" --workspace "%~dp0."
if errorlevel 1 (
    echo [ERROR] init_studio.py failed.
    pause
    exit /b 1
)
echo.
echo [3/4] Running interactive config setup wizard (press Enter for defaults)...
python "%~dp0skills\auto-make-short\scripts\setup_config.py" --workspace "%~dp0."
echo.
echo [4/4] Running System Doctor pre-flight check...
python "%~dp0skills\auto-make-short\scripts\setup_config.py" --workspace "%~dp0." --doctor
echo.
echo ====================================================================
echo   Setup complete! Open this folder in Antigravity / Claude / Cursor
echo   and send any topic (e.g. "ทำคลิปเรื่อง ...") to start One-Shot!
echo ====================================================================
pause
