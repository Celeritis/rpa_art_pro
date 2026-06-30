# Contexto del proyecto rpa_art_pro

Este es un agente RPA (máquina de estados) que automatiza actualización de
precios en un ERP mediante control de pantalla en Windows (pyautogui + opencv + pytesseract).

## Rol de Claude Code en este entorno (cloud, Linux, headless)
Claude Code se usa aquí EXCLUSIVAMENTE para:
- Asistencia técnica en planificación, diseño y arquitectura
- Revisión y mejora de código
- Análisis de la máquina de estados y lógica de negocio
- Documentación

Claude Code NO debe intentar ejecutar el agente RPA real (pyautogui, capturas
de pantalla, control de mouse/teclado) en este entorno — no tiene sentido
funcional en un contenedor Linux sin GUI. La ejecución real del RPA se hace
manualmente por el usuario en Windows local (CMD/PowerShell).