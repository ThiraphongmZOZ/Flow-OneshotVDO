@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ====================================================================
echo   Flow-OneshotVDO — YouTube Channel Login (Save Persistent Session)
echo ====================================================================
set /p CH="ใส่รหัสช่อง YouTube ที่ต้องการล็อกอิน (เช่น health, tech, main) [ค่าเริ่มต้น: health]: "
if "%CH%"=="" set CH=health
python "%~dp0skills\auto-make-short\scripts\upload_youtube.py" login --workspace "%~dp0." --channel "%CH%"
echo.
pause
