@echo off
cd /d "%~dp0"
echo ====================================================================
echo   Flow-OneshotVDO - YouTube Channel Login (Save Persistent Session)
echo ====================================================================
set /p CH=Enter YouTube channel key (e.g. health, tech, main) [default: health]: 
if "%CH%"==" set CH=health
python -u "%~dp0skills\auto-make-short\scripts\upload_youtube.py" login --workspace "%~dp0." --channel "%CH%"
echo.
pause
