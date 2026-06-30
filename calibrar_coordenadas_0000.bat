@echo off
setlocal
cd /d %~dp0
if exist .venv\Scripts\python.exe (
    .venv\Scripts\python.exe calibrar_coordenadas_0000.py --config rpa_config_0000.json
) else (
    py -3 calibrar_coordenadas_0000.py --config rpa_config_0000.json
)
echo.
pause
