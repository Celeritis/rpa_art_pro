> **ARCHIVADO — 2026-07-02.** Este documento ya no tiene vigencia normativa.
> Su contenido fue absorbido por `AGENTS.md` → "Convención de chats y bitácora".
> Se conserva únicamente como referencia histórica de diseño.

# PLAN DE TRABAJO — Configurar proyecto en GitHub

## Objetivo

Formalizar la operatoria de trabajo del proyecto `rpa_art_pro` para que el diseño y
construcción del Agente RPA (máquina de estados) — hecho íntegramente con Claude Code
sobre el repositorio de GitHub, asistido por múltiples chats individuales de Claude —
se sostenga con calidad de software factory: trazable, sin deriva documental, sin
pérdida de contexto entre sesiones, y escalable a medida que se acumulan semanas de
trabajo y decenas de chats.

Este plan no reemplaza a `AGENTS.md`, `CLAUDE.md` ni `RESUMEN.md` — los complementa.
Aquellos definen **reglas de trabajo y estado técnico**; este plan define **cómo se
organiza el trabajo en el tiempo**, a través de chats, bitácora y GitHub.

## Alcance

Cubre tres frentes que hoy no están formalizados:

1. Una bitácora de sesiones (`BITACORA.md`) que dé referencia precisa de qué se trató
   y resolvió en cada chat.
2. Una convención para administrar los chats de Claude.ai acumulados en este proyecto,
   antes de que se vuelvan inmanejables.
3. La correlación entre chats, bitácora y el repositorio GitHub (commits, ramas,
   issues), para que cualquier decisión sea rastreable desde el chat donde se tomó
   hasta el código donde se aplicó.

---

## Fases del plan

### Fase 0 — Base documental (completada)

`AGENTS.md`, `CLAUDE.md` y `RESUMEN.md` armonizados: reglas de trabajo, rol de Claude
Code, versionado, manejo de errores, arquitectura real del paquete `rpa_0002/`. Esta
fase ya está cerrada y es el cimiento de todo lo que sigue.

### Fase 1 — Incorporar `BITACORA.md`

Crear el archivo, su plantilla y su política de uso (diseño completo más abajo).
Incluye extender la sección "Sincronización obligatoria" de `AGENTS.md` para que
también contemple `BITACORA.md`.

**Entregable:** `BITACORA.md` en la raíz del repo, versionado en Git junto a los
otros `.md`.

### Fase 2 — Auditoría y reorganización de los chats ya acumulados

Antes de que la cantidad de chats existentes se vuelva inmanejable, hacer una pasada
única de consolidación (detalle completo más abajo, sección "Administración de chats
acumulados").

**Entregable:** entradas retroactivas en `BITACORA.md` por cada chat relevante ya
existente, y chats renombrados según la convención de la Fase 3.

### Fase 3 — Convención de nomenclatura y trazabilidad

Definir cómo se nombra cada chat nuevo, cómo se correlaciona con módulos (M0–M5,
infraestructura, documentación) y cómo se refleja eso en GitHub (issues, ramas).

**Entregable:** convención documentada (en este plan) y aplicada desde el primer
chat nuevo que se abra.

### Fase 4 — Rutina operativa

Reglas simples de cuándo abrir un chat nuevo, cuándo cerrarlo, cuándo actualizar
`BITACORA.md`, cuándo commitear. Esto es lo que se ejecuta día a día una vez
implementadas las fases anteriores.

### Fase 5 — Gobernanza continua

Revisión periódica (semanal o quincenal) del conjunto: chats abiertos vs. cerrados,
bitácora al día, issues de GitHub reflejando el estado real de cada módulo. Evita que
el sistema se degrade con el tiempo.

---

## Diseño completo de `BITACORA.md`

### Propósito

Dar una referencia cronológica y precisa de qué se trató, decidió y dejó pendiente en
cada sesión de trabajo — algo que ni el resumen automático de memoria de Claude ni la
búsqueda semántica entre chats garantizan con precisión, porque ambos son
aproximados. La bitácora es la fuente de verdad legible por humanos (y por Claude
Code) del **historial** del proyecto; `RESUMEN.md` es la fuente de verdad del
**estado actual**. No se duplican: la bitácora no repite el detalle técnico ya
documentado en `RESUMEN.md`, solo referencia qué sesión lo produjo.

### Ubicación y versionado

`BITACORA.md` vive en la raíz del repositorio, igual que `AGENTS.md`, `CLAUDE.md` y
`RESUMEN.md`. Se versiona en Git como cualquier otro archivo del proyecto — no es un
archivo de trabajo temporal.

### Estructura de cada entrada

Una entrada por **sesión de trabajo con resultado concreto** (no por cada mensaje, ni
por cada chat trivial de consulta rápida). Formato fijo, del más reciente al más
antiguo (orden cronológico inverso, para que lo último quede arriba):

```markdown
## 2026-07-02 14:32:10 — [DOCS] 01 Armonización AGENTS/CLAUDE/RESUMEN + arquitectura M0-M5
Chat: "[DOCS] 01 AGENTS.md / CLAUDE.md / RESUMEN.md / BITACORA.md — en proceso"
Descripción del chat: Armonización del ecosistema AGENTS, CLAUDE, RESUMEN y BITACORA.
Módulo/área: Documentación de gobernanza
Estado: En proceso

Tratado:
- Unificación de reglas de ejecución de Claude Code (nunca ejecuta, regla absoluta).
- Versionado híbrido: sufijo para archivos sueltos, carpeta para paquetes modulares.
- Incorporación de la capa funcional M0-M5 (window_manager, menu_navigator,
  screen_reader, data_entry, db_validator, config_manager) dentro de rpa_0002/.
- Política de manejo de errores: fila puntual se omite y continúa, falla sistémica
  aborta toda la corrida.

Resuelto:
- Umbral de confianza unificado a 0.90 en todos los configs (assets/ventana1_00.json
  incluido).
- Carpetas de salida canónicas: salida/ y evidencias/ (español).

Pendiente:
- Integrar la detección real de window_manager.py al pipeline de perception.py.
- Resolver el doble click de maximización de la ventana interior del ERP.

Commit/rama: (completar si aplica, ej. docs/harmonize-agents-claude-resumen)
```

Campos obligatorios: fecha y hora (`AAAA-MM-DD HH:MM:SS`, con segundos), título
corto, nombre del chat de origen (con su tag y número, ej. `[DOCS] 01 ... — en
proceso`), descripción del chat, módulo/área, estado (`En proceso` / `Cerrado` /
`Bloqueado`), qué se trató, qué quedó resuelto, qué quedó pendiente. El campo de
commit/rama es opcional pero recomendado cuando la sesión terminó en un cambio de
código real.

### Quién la actualiza y cuándo

- Se actualiza **al cierre de cada chat** que produjo una decisión, un cambio de
  documentación, o un cambio de código — no hace falta esperar a una sesión de
  "cierre de proyecto".
- La actualiza Claude (en el chat de Claude.ai) o Claude Code (si el cierre ocurre
  directamente en una tarea de código), como último paso antes de dar la tarea por
  terminada — de la misma manera que ya se exige el "Formato al terminar una
  modificación" en `AGENTS.md`.
- Si una sesión no produjo nada accionable (una duda resuelta con una respuesta
  directa, sin cambios ni decisiones), no necesita entrada — la bitácora registra
  trabajo, no conversación.

### Política de archivado

Para que no crezca sin control:

- Cuando `BITACORA.md` supere aproximadamente 40–50 entradas (o dos-tres meses de
  trabajo activo, lo que ocurra primero), archivar las entradas más antiguas a
  `docs/bitacora/BITACORA_2026_S1.md` (por semestre), dejando en `BITACORA.md` solo
  las entradas recientes y un índice de los archivos históricos al final.
- El archivado es una tarea de mantenimiento explícita (Fase 5), no automática — se
  hace a propósito, se avisa en el resumen de esa tarea, y nunca se borra historia.

### Integración con `AGENTS.md`

Extender la sección "Sincronización obligatoria entre AGENTS.md, CLAUDE.md y
RESUMEN.md" para incluir `BITACORA.md` como cuarto archivo del esquema, con la regla:
toda sesión que cierre con una decisión, cambio de código o cambio de documentación
debe dejar su entrada en `BITACORA.md` antes de considerarse terminada.

---

## Administración de chats acumulados

Con varios chats de temas distintos ya abiertos, y sabiendo que en una semana esto
puede volverse inmanejable, la recomendación profesional es una auditoría única
seguida de una disciplina simple hacia adelante — no un sistema complejo.

### Paso 1 — Auditoría retroactiva (una sola vez)

Revisar cada chat existente y, por cada uno que haya producido algo concreto (una
decisión, un archivo, un diseño), crear su entrada correspondiente en `BITACORA.md`
con el formato de arriba. Los chats de exploración pura, sin resultado, se pueden
dejar sin entrada — no hace falta rescatar todo, solo lo que importa para el futuro.

### Paso 2 — Convención de nombres de chat

Renombrar cada chat (los de Claude.ai se pueden renombrar) con este formato:

```
[TAG] NN Tema corto — estado
```

Donde `TAG` identifica el área (tabla abajo), y `NN` es un correlativo de dos
dígitos, creciente desde `00`, por cada nuevo chat dentro del mismo `TAG` — el
primer chat `[DOCS]` es `00`, el segundo `01`, y así sucesivamente. Esto da,
además del área, el orden relativo de los chats de un mismo tema sin depender de
la fecha de creación que muestra la interfaz.

| Tag | Área |
|---|---|
| `[M0]`…`[M5]` | Cada módulo funcional (config_manager, window_manager, menu_navigator, screen_reader, data_entry, db_validator) |
| `[INFRA]` | Infraestructura del paquete (config, safety, perception, runner, audit) |
| `[DOCS]` | AGENTS.md / CLAUDE.md / RESUMEN.md / BITACORA.md |
| `[PLAN]` | Planificación, este tipo de documento |
| `[BUG]` | Diagnóstico o corrección de un problema puntual |

`estado` es simplemente `en proceso`, `cerrado`, o `bloqueado`, actualizado a mano
cuando cambia. Ejemplo real, aplicado a esta sesión: `[DOCS] 01 AGENTS.md / CLAUDE.md
/ RESUMEN.md / BITACORA.md — en proceso` (el `01` porque es el segundo chat `[DOCS]`
del proyecto — el primero, `00`, fue el análisis inicial del agente y su despliegue
en GitHub).

### Paso 3 — Regla "un chat = una unidad de trabajo"

Hacia adelante, cada chat nuevo se abre para **una** tarea concreta (un módulo, un
bug, una revisión de documentación) y se cierra (queda con estado `cerrado` en su
título, y con su entrada en `BITACORA.md`) cuando esa tarea termina. Si surge un tema
nuevo sin relación directa, se abre un chat nuevo en vez de seguir estirando uno
existente. Esto evita el problema real de fondo: chats larguísimos que mezclan cinco
temas son los que se vuelven imposibles de rastrear, no la cantidad de chats en sí.

### Paso 4 — GitHub como backlog persistente

La bitácora es cronológica (qué pasó y cuándo); para saber **el estado actual de cada
módulo de un vistazo** conviene un tablero, no una lista cronológica. Se recomienda:

- Un **Issue de GitHub por módulo** (M0–M5, más uno de infraestructura y uno de
  documentación), con la lista de tareas pendientes de ese módulo como checklist.
- Cada Issue referencia, en su descripción o comentarios, los chats y entradas de
  `BITACORA.md` relevantes (alcanza con el título tal como quedó renombrado).
- Opcional pero recomendable: un **GitHub Project** (tablero kanban simple: Por
  hacer / En progreso / Hecho) con esos mismos issues, para tener de un vistazo el
  estado de los seis módulos sin tener que leer la bitácora completa.

Con esto quedan tres capas complementarias, cada una con su rol, sin superposición:

| Herramienta | Responde a |
|---|---|
| `BITACORA.md` | ¿Qué pasó, en qué chat, y cuándo? |
| GitHub Issues/Project | ¿Cómo está cada módulo *ahora mismo*? |
| `RESUMEN.md` | ¿Qué existe realmente en el código, hoy? |

### Paso 5 — Cadencia de revisión

Una vez por semana (o cada vez que se note que la lista de chats crece sin control):
revisar chats sin cerrar, pasar lo pendiente a issues si no lo está, y confirmar que
`BITACORA.md` y `RESUMEN.md` reflejan la realidad. Esto es la Fase 5 del plan general,
y no debería tomar más de 10-15 minutos si las fases anteriores se siguieron.

---

## Criterios de aceptación del plan

- `BITACORA.md` existe, versionado en el repo, con al menos las entradas retroactivas
  de las sesiones más relevantes ya ocurridas.
- `AGENTS.md` actualizado con la regla de sincronización extendida a `BITACORA.md`.
- Los chats activos del proyecto están renombrados según la convención `[TAG] Tema —
  estado`.
- Existe al menos un Issue de GitHub por módulo (M0–M5) reflejando su estado real.
- Queda establecida la regla "un chat = una unidad de trabajo" para todo trabajo
  futuro.
