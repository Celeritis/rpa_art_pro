@echo off
setlocal
cd /d %~dp0
if exist .venv\Scripts\python.exe (
    .venv\Scripts\python.exe capturar_pantalla_0000.py --config rpa_config_0000.json --prefijo manual
) else (
    py -3 capturar_pantalla_0000.py --config rpa_config_0000.json --prefijo manual
)
echo.
pause
