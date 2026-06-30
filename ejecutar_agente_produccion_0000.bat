@echo off
setlocal
cd /d %~dp0
echo ATENCION: en version 0000 produccion esta bloqueada por configuracion.
echo Este BAT solo verifica que el bloqueo funcione.
if exist .venv\Scripts\python.exe (
    .venv\Scripts\python.exe actualizar_art_pro_rpa_0000.py --config rpa_config_0000.json --mode produccion --limit 1
) else (
    py -3 actualizar_art_pro_rpa_0000.py --config rpa_config_0000.json --mode produccion --limit 1
)
echo.
pause
