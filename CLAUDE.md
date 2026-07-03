# Contexto del proyecto rpa_art_pro

Este es un agente RPA (máquina de estados) que automatiza la actualización del campo
`Art.Pro.` en un ERP legacy accedido vía X2Go, mediante control de pantalla en Windows
(pyautogui + opencv + pytesseract). El detalle técnico completo está en `RESUMEN.md`;
las reglas de trabajo completas — incluida la convención de chats y bitácora — están
en `AGENTS.md`. Este archivo es solo el resumen de alcance para Claude Code y no debe
duplicar contenido de los otros dos.

## Rol de Claude Code en este entorno (cloud, Linux, headless)

Claude Code se usa aquí EXCLUSIVAMENTE para:

- Asistencia técnica en planificación, diseño y arquitectura.
- Programación, refactor y revisión de código.
- Análisis de la máquina de estados y la lógica de negocio.
- Documentación.

**Claude Code nunca ejecuta el agente RPA, ni corre simulaciones, lint, tests o
cualquier otro comando localmente en este proyecto.** Esta regla es absoluta y no
depende del entorno: no cambia si en algún momento Claude Code corriera sobre Windows
en vez de Linux. La razón no es solo que este contenedor Linux no tiene GUI y por lo
tanto `pyautogui` no tendría sentido funcional aquí — es una decisión de trabajo: toda
ejecución (validación, simulación, pruebas, producción) es responsabilidad exclusiva
del programador, manual, en su propio equipo Windows (CMD/PowerShell).

Esta regla aplica por igual a la capa de infraestructura y a la capa funcional
M0–M5 del paquete `rpa_0002\`: aunque módulos como `window_manager.py` ya realizan
detección visual real, Claude Code puede diseñarlos, programarlos y refactorizarlos,
pero nunca los ejecuta.

Ver `AGENTS.md` para la política completa (versionado, manejo de errores, modos de
ejecución del agente, convención de chats y bitácora, criterios de aceptación).
