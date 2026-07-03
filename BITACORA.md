# BITACORA — rpa_art_pro

Registro cronológico de sesiones de trabajo con resultado concreto (decisión, cambio
de documentación, o cambio de código). No registra conversación sin resultado
accionable. Ver `AGENTS.md` → "Convención de chats y bitácora" para la política
completa de uso, formato de entrada y archivado.

Formato de fecha/hora: `AAAA-MM-DD HH:MM:SS` (con segundos, huso horario GMT-3), en
todas las referencias temporales de este archivo.

Convención de nombre de chat: `[TAG] NN Título — estado`, donde `NN` es un
correlativo de dos dígitos, creciente desde `00`, por cada nuevo chat dentro del
mismo `TAG` (ej. el primer chat `[DOCS]` es `00`, el segundo `01`, etc.).

Orden: más reciente arriba.

---

## 2026-07-02 22:12:14 — [DOCS] 02 Auditoría y armonización final de AGENTS/CLAUDE/RESUMEN/BITACORA
Chat: "[DOCS] 02 AGENTS.md / CLAUDE.md / RESUMEN.md / BITACORA.md / PLAN_TRABAJO.md — cerrado"
Descripción del chat: Auditoría de coherencia lógica entre los cinco `.md` de
gobernanza, corrección de inconsistencias detectadas y eliminación de la
redundancia que introducía `PLAN_TRABAJO.md` como documento vivo separado.
Módulo/área: Documentación de gobernanza
Estado: Cerrado

Tratado:
- Auditoría completa de `AGENTS.md`, `CLAUDE.md`, `RESUMEN.md`, `BITACORA.md` y
  `PLAN_TRABAJO.md` en busca de incoherencias, superposición de roles y
  desalineación de versionado.
- Decisión de eliminar `PLAN_TRABAJO.md` como documento de gobernanza vivo:
  su contenido vigente (nomenclatura de chats, regla "un chat = una unidad de
  trabajo", política de archivado de `BITACORA.md`, recomendación de Issues de
  GitHub, cadencia de revisión) se absorbió en `AGENTS.md`, sección "Convención
  de chats y bitácora". El archivo original queda archivado sin vigencia
  normativa en `docs\PLAN_TRABAJO.md`.
- Incorporación a `RESUMEN.md` de la capa funcional M0–M5
  (`config_manager.py`, `window_manager.py`, `menu_navigator.py`,
  `screen_reader.py`, `data_entry.py`, `db_validator.py`) en el árbol del
  paquete `rpa_0002/` y en una tabla de responsabilidades propia — antes
  ausente pese a que `AGENTS.md` ya la reflejaba en su propio árbol.
- Corrección de la descripción de la versión 0002 en `RESUMEN.md`: se separó
  explícitamente la capa de infraestructura (sin captura de pantalla) de la
  capa funcional M0–M5 (con percepción visual real desde M1 en adelante), que
  había quedado descripta de forma contradictoria entre archivos.
- Documentación explícita, en `RESUMEN.md`, del riesgo abierto sobre cómo se
  aplicarán los invariantes de seguridad (`allow_mouse_actions`,
  `allow_keyboard_actions`, umbral de confianza) a los módulos M0–M5 una vez
  integrados a `runner.py`.
- Actualización del árbol de proyecto en `AGENTS.md` para incluir `BITACORA.md`
  y `docs\PLAN_TRABAJO.md` (archivado), ausentes en la versión anterior del
  árbol pese a estar ya vigentes.
- Incorporación explícita, en `AGENTS.md` → "Política de versionado", del
  esquema de sufijo de dos dígitos usado por los assets de calibración
  (`assets\ventana1_00.json`), antes no contemplado por el esquema general de
  cuatro dígitos.
- Unificación de estilo de rutas (siempre `\`, notación Windows) entre los
  cuatro archivos vigentes.

Resuelto:
- `PLAN_TRABAJO.md` deja de ser un archivo de gobernanza activo; el esquema de
  sincronización obligatoria queda limitado a cuatro archivos: `AGENTS.md`,
  `CLAUDE.md`, `RESUMEN.md`, `BITACORA.md`.
- `RESUMEN.md` y `AGENTS.md` quedan alineados respecto a la existencia y estado
  de la capa funcional M0–M5.
- Convención de chats, política de archivado de `BITACORA.md` y recomendación
  de Issues de GitHub quedan consolidadas en un único lugar (`AGENTS.md`),
  eliminando la duplicación entre ese archivo y el antiguo `PLAN_TRABAJO.md`.

Pendiente:
- Integrar la detección real de `window_manager.py` (M1) al pipeline de
  `perception.py`/`runner.py`, incluyendo la definición formal de cómo se le
  aplican los invariantes de seguridad (heredado de la entrada `[DOCS] 01`).
- Resolver el doble click de maximización de la ventana interior del ERP
  (heredado de la entrada `[DOCS] 01`).
- Crear los Issues de GitHub por módulo (M0–M5, INFRA, DOCS) (heredado de la
  entrada `[DOCS] 01`).
- Completar retroactivamente el detalle real (Tratado/Resuelto/Pendiente) de la
  entrada `[DOCS] 00`, hoy parcial.
- Mover físicamente `PLAN_TRABAJO.md` a `docs\PLAN_TRABAJO.md` en el repositorio
  (tarea de Git, fuera del alcance de este chat de documentación).

Commit/rama: (pendiente — se agregará al hacer el commit de estos `.md`)
Commit/rama:  fae5a69 — docs: armonizar AGENTS/CLAUDE/RESUMEN/BITACORA y archivar PLAN_TRABAJO.md en docs/
---

## 2026-07-02 HH:MM:SS — [DOCS] 01 AGENTS.md / CLAUDE.md / RESUMEN.md / BITACORA.md
Chat: "[DOCS] 01 AGENTS.md / CLAUDE.md / RESUMEN.md / BITACORA.md — cerrado"
Descripción del chat: Armonización del ecosistema AGENTS, CLAUDE, RESUMEN y BITACORA.
Módulo/área: Documentación de gobernanza / planificación
Estado: Cerrado

> Nota: este chat cubre varios temas distintos en una sola conversación larga —
> exactamente el patrón que la convención de chats recomienda evitar hacia
> adelante ("un chat = una unidad de trabajo"). Se deja registrado como una sola
> entrada extensa porque así ocurrió, no porque sea el formato deseado para
> chats nuevos. Los desajustes de sincronización que esta sesión dejó sin
> cerrar del todo (M0–M5 no reflejado en `RESUMEN.md`) se resolvieron en la
> entrada `[DOCS] 02`.

Tratado:
- Revisión y corrección de `AGENTS.md` recién reescrito por el usuario, antes de
  mergear a GitHub: rol de Claude Code sin ejecución (regla absoluta), versionado
  híbrido (sufijo para archivos sueltos, carpeta para paquetes modulares),
  estructura real del proyecto.
- Corrección de `CLAUDE.md`: alineado con la regla de no-ejecución absoluta.
- Corrección de `RESUMEN.md`: nombres de carpetas de salida en español
  (`salida/`, `evidencias/`), incorporación prevista de la capa funcional M0-M5
  (`config_manager`, `window_manager`, `menu_navigator`, `screen_reader`,
  `data_entry`, `db_validator`) coexistiendo con la infraestructura ya construida
  en `rpa_0002/` — aplicada de forma completa recién en `[DOCS] 02`.
- Incorporación de `assets/ventana1_00.json` como segundo archivo de
  configuración, distinto de `rpa_config_0002.json`.
- Discusión sobre la profesionalidad de dividir la gobernanza en varios `.md`.
- Diseño de `PLAN_TRABAJO.md` y de esta misma bitácora, a partir de una pregunta
  operativa sobre organización de chats dentro de un Project de Claude.ai.
- Definición y ajuste iterativo de la convención de nombres de chat (primero
  `[TAG] Tema — estado`, luego `[TAG] NN Título — estado`).
- Cambio de formato de fecha/hora: primero sin segundos, luego con segundos
  (`AAAA-MM-DD HH:MM:SS`).

Resuelto:
- Umbral de confianza unificado a 0.90 en todos los configs (`assets/ventana1_00.json`
  incluido).
- Política de manejo de errores: fila puntual del CSV se omite y la corrida
  continúa; falla sistémica (ancla no encontrada, X2Go congelado, config
  inválida) aborta toda la corrida (circuit breaker).
- Regla de sincronización obligatoria entre `AGENTS.md`, `CLAUDE.md`,
  `RESUMEN.md` y `BITACORA.md`.
- Convención de nombres de chat: `[TAG] NN Título — estado`.
- Regla "un chat = una unidad de trabajo" hacia adelante.
- Tres capas complementarias definidas: `BITACORA.md` (historial), GitHub
  Issues/Project (estado actual por módulo), `RESUMEN.md` (estado real del código).

Pendiente:
- (resuelto en `[DOCS] 02`) Integrar la capa M0-M5 a la documentación de
  `RESUMEN.md`.
- Ver entrada `[DOCS] 02` para el detalle actualizado de pendientes técnicos y
  de gobernanza documental.

Commit/rama:  fae5a69 — docs: armonizar AGENTS/CLAUDE/RESUMEN/BITACORA y archivar PLAN_TRABAJO.md en docs/

---

## 2026-XX-XX HH:MM:SS — [DOCS] 00 Análisis inicial RPA / GitHub
Chat: "[DOCS] 00 Análisis inicial RPA /GitHub — en proceso"
Descripción del chat: Análisis inicial del Agente RPA y despliegue en GitHub del
proyecto.
Módulo/área: Análisis inicial / despliegue en GitHub
Estado: En proceso

> Entrada parcial: se registra a partir del nombre y la descripción que dio el
> usuario, no de contenido revisado directamente en este chat (no tengo acceso a
> esa conversación). Falta completar "Tratado", "Resuelto" y "Pendiente" con el
> detalle real de esa sesión, y la fecha exacta. Ver entrada `[DOCS] 02` →
> "Pendiente" para el seguimiento de esta tarea.

Tratado:
- (a completar por el usuario — según la descripción: análisis inicial del
  Agente RPA y el despliegue del proyecto en GitHub)

Resuelto:
- (a completar)

Pendiente:
- (a completar)

Commit/rama: (a completar)

---

<!--
Plantilla para nueva entrada — copiar y completar:

## AAAA-MM-DD HH:MM:SS — [TAG] NN Título corto
Chat: "[TAG] NN Título — estado"
Descripción del chat:
Módulo/área:
Estado: En proceso / Cerrado / Bloqueado

Tratado:
-

Resuelto:
-

Pendiente:
-

Commit/rama:
-->
