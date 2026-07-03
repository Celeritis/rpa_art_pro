# AGENTS.md - RPA Art.Pro.

## Contexto operativo

Este proyecto se trabaja en Windows, dentro de la carpeta local:

```text
C:\PreciosERP\rpa_art_pro
```

Repositorio remoto: `github.com/Celeritis/rpa_art_pro` (privado).

La finalidad del proyecto es construir un agente RPA para Windows/X2Go/ERP que actualice el campo `Art.Pro.` mediante una máquina de estados verificable, con logs, evidencias y pruebas razonables.

El proyecto se trabaja **con Git**. El control de cambios queda bajo responsabilidad directa del usuario, quien administra por su cuenta:

- snapshots locales;
- backups externos;
- restauración manual ante errores;
- aprobación final de los cambios (merge a `main`).

Todas las operaciones y modificaciones del agente deben quedar registradas en `C:\PreciosERP\rpa_art_pro\logs`. Las pruebas las realiza el programador en su equipo Windows; cada prueba deja logs y evidencias en `C:\PreciosERP\rpa_art_pro\logs` y `C:\PreciosERP\rpa_art_pro\evidencias` respectivamente.

Para el estado técnico actual del proyecto (versión activa, módulos implementados, máquina de estados concreta), ver `RESUMEN.md`. Para el historial de sesiones y decisiones, ver `BITACORA.md`. Este archivo (`AGENTS.md`) define las reglas de trabajo; los otros dos describen, respectivamente, qué existe hoy y qué pasó a lo largo del tiempo.

## Regla principal

El agente RPA nunca debe operar por tanteo.

Todo avance debe seguir el ciclo:

```text
percibir -> clasificar -> decidir -> actuar -> verificar -> registrar
```

Si el estado visual no puede identificarse con confianza suficiente, el flujo operativo del RPA debe detenerse y registrar evidencia. No se debe continuar con clicks, teclas o acciones sobre el ERP por suposición.

Esta regla limita la **operación real sobre el ERP**, no la programación. Claude Code puede crear, modificar y refactorizar código para implementar estas capacidades cuando la tarea lo indique.

## Rol de Claude Code

Claude Code tiene permiso completo de lectura y escritura dentro de:

```text
C:\PreciosERP\rpa_art_pro
```

Permisos permitidos dentro de la carpeta del proyecto:

```text
leer archivos;
crear archivos;
modificar archivos;
renombrar archivos;
eliminar archivos cuando la tarea lo indique;
crear nuevas versiones (sufijo o paquete, según corresponda — ver "Política de versionado");
actualizar documentación;
agregar pruebas;
modificar scripts .py, .bat, .json, .md y otros archivos del proyecto.
```

**Claude Code nunca ejecuta nada localmente en este proyecto.** No ejecuta el agente RPA, no corre simulaciones, no corre lint, no corre tests, no corre `pytest`, no valida configuraciones ejecutando código — ni siquiera cuando la acción sería técnicamente inofensiva o no destructiva. Esta regla es absoluta y no depende del entorno: aplica igual en el contenedor cloud (Linux, sin GUI, donde además `pyautogui` no tendría sentido funcional) que en un eventual entorno Windows. Toda ejecución, incluidas las simulaciones y validaciones, la realiza el programador humano en su propio equipo Windows (CMD/PowerShell).

Claude Code debe aplicar directamente lo diseñado en el prompt del usuario, sin pedir confirmaciones redundantes, salvo que falte un dato técnico indispensable o que la instrucción sea ambigua de forma riesgosa.

El trabajo se divide así: diseño, arquitectura, programación, revisión de código y documentación en Claude / Claude Code; ejecución local (validación, simulación, pruebas, producción) siempre a cargo del programador, con PowerShell, en Windows 10/11.

## Política de versionado

El proyecto usa un esquema **incremental y aditivo**: una versión nueva no borra ni reemplaza a las anteriores, salvo indicación explícita del usuario.

Hay tres formas de versionar, según la naturaleza del artefacto:

**1. Archivos sueltos en la raíz** (scripts de entrada, configs, mapas de interacción) → **sufijo numérico de cuatro dígitos** en el nombre del archivo:

- `_0000`, `_0001`, `_0002`, `_0003`...
- Ejemplos reales: `actualizar_art_pro_rpa_0000.py`, `rpa_config_0000.json`, `actualizar_art_pro_rpa_0002.py`, `interaction_map_0002.json`.
- Los `.bat` de lanzamiento siguen el mismo sufijo que el script que invocan (ej. `ejecutar_agente_simulacion_0000.bat`).

**2. Versiones con arquitectura modular** (varios módulos internos con responsabilidades separadas) → **carpeta con el mismo sufijo numérico de cuatro dígitos**, sin sufijo dentro de la carpeta:

- Ejemplo real: paquete `rpa_0002\` con la capa de infraestructura (`models.py`, `config.py`, `paths.py`, `safety.py`, `interaction_map.py`, `input_csv.py`, `perception.py`, `audit.py`, `runner.py`) y la capa funcional M0–M5 (`config_manager.py`, `window_manager.py`, `menu_navigator.py`, `screen_reader.py`, `data_entry.py`, `db_validator.py`) — el número de versión ya está dado por el nombre de la carpeta, así que ningún módulo interno lo repite en su nombre.
- El script de entrada en la raíz (`actualizar_art_pro_rpa_0002.py`) es el punto de entrada que importa el paquete `rpa_0002\`.

**3. Assets de calibración/ventana** (`assets\`) → **sufijo numérico de dos dígitos**, esquema propio y distinto del anterior, por tratarse de artefactos de calibración visual y no de código ejecutable ni de configuración de seguridad:

- Ejemplo real: `ventana1_00.json`. Una revisión futura de calibración sería `ventana1_01.json`.
- Esta excepción al esquema de cuatro dígitos queda autorizada explícitamente en este archivo. Ningún otro archivo de `assets\` puede adoptar un esquema de sufijo distinto sin agregarlo aquí.

Reglas comunes a las tres formas:

- No usar nombres extensos ni ambiguos: `final`, `nuevo`, `ok`, `corregido`, `test`, `copia` están prohibidos, tanto para archivos como para carpetas.
- Cuando la tarea indique modificar la versión activa, Claude Code puede modificar los archivos directamente.
- Cuando la tarea indique crear una nueva versión, Claude Code debe crear el siguiente sufijo (archivo, carpeta o asset, según corresponda) sin tocar las versiones anteriores.
- `AGENTS.md`, `CLAUDE.md`, `RESUMEN.md` y `BITACORA.md` viven en la raíz del proyecto, fuera de este esquema de versionado, y se actualizan cuando el usuario lo pida explícitamente.

## Estructura del proyecto

Estructura base esperada (refleja el estado real descrito en `RESUMEN.md`):

```text
C:\PreciosERP\rpa_art_pro
│
├─ entrada\
├─ salida\
├─ evidencias\
├─ logs\
├─ docs\
│   ├─ PLAN_TRABAJO.md                (archivado — diseño histórico de BITACORA.md
│   │                                   y de la convención de chats; contenido
│   │                                   vigente absorbido en este archivo, sección
│   │                                   "Convención de chats y bitácora")
│   └─ bitacora\                      (archivo semestral de BITACORA.md cuando
│                                       corresponda — ver esa sección)
├─ tests\
│
├─ assets\
│   ├─ ventana1_00.json               (config de ventana/interacción/calibración)
│   └─ anclaje_azul.PNG
│
├─ rpa_0002\                          (paquete modular de la versión 0002)
│   ├─ __init__.py
│   ├─ models.py
│   ├─ config.py                      (carga rpa_config_0002.json — seguridad/modo)
│   ├─ paths.py
│   ├─ safety.py
│   ├─ interaction_map.py
│   ├─ input_csv.py
│   ├─ perception.py
│   ├─ audit.py
│   ├─ runner.py
│   ├─ config_manager.py              (M0 - carga assets/ventana1_00.json)
│   ├─ window_manager.py              (M1 - detección/maximización de ventana)
│   ├─ menu_navigator.py              (M2 - navegación del árbol de menú)
│   ├─ screen_reader.py               (M3 - OCR y detección de campos)
│   ├─ data_entry.py                  (M4 - escritura de datos desde CSV)
│   └─ db_validator.py                (M5 - validación contra BD, solo lectura)
│
├─ actualizar_art_pro_rpa_0000.py
├─ actualizar_art_pro_rpa_0001.py
├─ actualizar_art_pro_rpa_0002.py
├─ calibrar_coordenadas_0000.py
├─ capturar_pantalla_0000.py
├─ rpa_config_0000.json
├─ rpa_config_0002.json
├─ interaction_map_0002.json
├─ requirements.txt
├─ requirements-cloud.txt
├─ instalar_dependencias_0000.bat
├─ ejecutar_agente_simulacion_0000.bat
├─ ejecutar_agente_semiautomatico_0000.bat
├─ ejecutar_agente_produccion_0000.bat
├─ capturar_pantalla_0000.bat
├─ calibrar_coordenadas_0000.bat
├─ AGENTS.md
├─ CLAUDE.md
├─ RESUMEN.md
└─ BITACORA.md
```

Las carpetas compartidas tienen esta función:

```text
entrada\       CSV/XLSX de entrada.
salida\        resultados finales por ejecución (ej. salida\<run_id>\resultado.csv).
evidencias\    capturas de pantalla y pruebas visuales por ejecución (ej. evidencias\<run_id>\*.png).
logs\          logs por ejecución, formato JSONL/CSV/TXT (ej. logs\<run_id>\events.jsonl).
docs\          documentación técnica adicional y archivo histórico (PLAN_TRABAJO.md,
               docs\bitacora\ para semestres archivados de BITACORA.md).
tests\         pruebas automatizadas o semiautomatizadas.
assets\        imágenes de anclaje visual (ej. anclaje_azul.PNG) y assets\ventana1_00.json.
```

Nota: las rutas de salida documentadas en `RESUMEN.md` deben usar siempre `salida\` y `evidencias\` (español), nunca `output\` o `evidence\`.

## Raíz obligatoria del proyecto

Toda ruta interna debe apuntar a:

```text
C:\PreciosERP\rpa_art_pro
```

No usar rutas antiguas como `C:\PreciosERP\entrada`, `C:\PreciosERP\salida`, `C:\PreciosERP\evidencias`, `C:\PreciosERP\logs`.

Las rutas correctas son `C:\PreciosERP\rpa_art_pro\entrada`, `...\salida`, `...\evidencias`, `...\logs`.

## Reglas no negociables de seguridad RPA

Estas reglas aplican a la **ejecución operativa sobre el ERP**, no a la programación de archivos.

- No accionar sobre el ERP si el estado de pantalla no fue identificado con confianza suficiente.
- No asumir que una pantalla está visible sin evidencia.
- No usar coordenadas nuevas sin justificar cómo fueron calibradas (nunca coordenadas de escritorio absolutas; siempre relativas al viewport del ERP calculado por template matching).
- No seguir una secuencia de clicks por tanteo, ni a ciegas.
- No mezclar percepción, decisión y acción en una única función monolítica.
- No avanzar en modo operativo real si faltan logs, evidencias o criterio de aceptación.

Claude Code sí puede programar, refactorizar, crear funciones, agregar estados, preparar transiciones, editar configuraciones y generar pruebas para implementar estas reglas — pero nunca las ejecuta (ver "Rol de Claude Code").

## Máquina de estados

La arquitectura separa claramente:

```text
percepción     captura, OCR, detección visual, clasificación de pantalla.
estado         estado actual detectado y confianza asociada.
decisión       transición permitida según estado actual.
acción         click, tecla o interacción atómica.
verificación   confirmación del estado esperado después de la acción.
auditoría      logs, capturas y trazabilidad.
```

Cada transición debe tener:

```text
estado_origen
precondición visual
confianza mínima
acción permitida
estado_destino esperado
timeout máximo
acción ante falla
evidencia obligatoria
```

Si no se cumple la precondición visual, la transición operativa no debe ejecutarse.

Los estados concretos del ERP (`S0_MENU_ARBOL_PRINCIPAL`, `S1_GRILLA_EDITA_MERCADERIA`, etc.), el mapa de interacciones y el flujo de ejecución real están documentados en `RESUMEN.md` — este archivo define el marco, `RESUMEN.md` la instancia actual.

## Umbral de confianza

Salvo instrucción explícita distinta, usar como criterio único:

```text
confianza mínima: 0.90
```

Si la confianza es menor que `0.90`, el agente operativo debe:

```text
1. detener el flujo (o la fila, según corresponda — ver "Manejo de errores");
2. guardar captura;
3. registrar log;
4. informar el estado como no confiable;
5. no ejecutar acciones sobre la pantalla.
```

Este umbral es único y global: ningún archivo de configuración (`rpa_config_0002.json`, `assets\ventana1_00.json` u otro futuro) puede declarar un umbral de confianza más permisivo (ej. `0.80`) para ningún módulo, incluidos los módulos funcionales M0–M5, salvo que el usuario lo autorice explícitamente y por escrito en este archivo.

## Manejo de errores

Se distinguen dos niveles de falla durante una corrida:

**1. Falla puntual de una fila del CSV** (ej. no se pudo clasificar el estado con confianza suficiente para ese artículo puntual, OCR ilegible en ese campo, dato de entrada inválido):

- Se registra el error en el log (`events.jsonl`) con el detalle y el código/artículo afectado.
- Se omite esa fila.
- La corrida **continúa** con la siguiente fila.
- La fila omitida queda reflejada en `resultado.csv` con su estado de error, nunca en silencio.

**2. Falla sistémica** (ej. ancla visual del ERP no encontrada, pantalla negra de X2Go / sesión remota perdida, ventana del ERP no responde, configuración inválida):

- Se aborta **toda la corrida** de inmediato (circuit breaker).
- Se guarda evidencia y log del momento de la falla.
- No se reintenta automáticamente ni se continúa con las filas restantes.

Ningún error, de ningún nivel, se oculta ni se descarta sin dejar registro en `logs\`.

## Modos permitidos

Hay dos capas de "modos" en este proyecto, que no deben confundirse:

**A. Modos de colaboración** (cómo trabaja Claude Code con el usuario):

### Modo implementación directa

Es el modo normal de trabajo con Claude Code.

Permitido: leer archivos; analizar estructura; editar archivos; crear archivos nuevos; crear versiones nuevas; modificar documentación; agregar o modificar pruebas; informar resultados de forma breve y verificable.

Prohibido: ejecutar cualquier comando localmente (incluye simulación, lint, tests, `pytest`); ocultar errores; afirmar que algo fue probado si no fue probado.

### Modo auditoría

Permitido: leer archivos; analizar estructura; detectar riesgos; proponer plan; listar archivos que deberían modificarse. Si el usuario pide solo diagnóstico, no editar archivos.

**B. Modos de ejecución del agente RPA** (siempre ejecutados por el programador vía CLI en Windows, nunca por Claude Code):

- `validate` — valida configuración y mapa de interacciones sin leer el CSV.
- `simulate` — recorre el CSV completo, sin GUI ni acciones físicas sobre el ERP.
- `semiautomatico` — requiere confirmación humana antes de cualquier acción irreversible sobre el ERP. Bloqueado hasta homologación explícita.
- `produccion` — opera realmente sobre el ERP. Solo se habilita cuando el usuario lo pide explícitamente y decide que están dadas las condiciones de respaldo, simulación y control (`production_armed = true`).

Los modos `semiautomatico` y `produccion` bloqueados devuelven `PolicyBlockedError` (código de salida 30) — ver `RESUMEN.md` para la tabla completa de códigos de salida.

## Comandos seguros

Estos comandos los ejecuta el programador desde `C:\PreciosERP\rpa_art_pro`, nunca Claude Code.

```bat
instalar_dependencias_0000.bat
ejecutar_agente_simulacion_0000.bat
capturar_pantalla_0000.bat
calibrar_coordenadas_0000.bat
pytest -q
```

Para la versión modular activa (`rpa_0002`):

```bat
py actualizar_art_pro_rpa_0002.py --config rpa_config_0002.json --mode validate
py actualizar_art_pro_rpa_0002.py --config rpa_config_0002.json --mode simulate
py actualizar_art_pro_rpa_0002.py --config rpa_config_0002.json --mode simulate --limit 10
```

## Formato al terminar una modificación

Después de un cambio de programación, informar de forma breve:

```text
1. archivos creados;
2. archivos modificados;
3. archivos eliminados o renombrados, si los hubo;
4. dependencias agregadas, si las hubo;
5. comandos ejecutados (siempre "ninguno" para Claude Code);
6. pruebas realizadas (siempre "ninguna" para Claude Code — las corre el programador);
7. pruebas pendientes;
8. riesgos residuales relevantes.
```

No afirmar que algo funciona si no fue probado. Si no se ejecutó una prueba, decir explícitamente: `No probado.`

## Convención de chats y bitácora

Esta sección es la única fuente de verdad para cómo se organiza el trabajo en el
tiempo (chats de Claude.ai, `BITACORA.md`, GitHub). Reemplaza al antiguo
`PLAN_TRABAJO.md`, cuyo diseño ya se aplicó y que queda archivado como referencia
histórica en `docs\PLAN_TRABAJO.md`, sin vigencia normativa propia.

### Nomenclatura de chats

Cada chat de trabajo se nombra:

```text
[TAG] NN Título corto — estado
```

- `TAG` identifica el área:

| Tag | Área |
|---|---|
| `[M0]`…`[M5]` | Cada módulo funcional (config_manager, window_manager, menu_navigator, screen_reader, data_entry, db_validator) |
| `[INFRA]` | Infraestructura del paquete (config, safety, perception, runner, audit) |
| `[DOCS]` | AGENTS.md / CLAUDE.md / RESUMEN.md / BITACORA.md |
| `[BUG]` | Diagnóstico o corrección de un problema puntual |

- `NN` es un correlativo de dos dígitos, creciente desde `00`, por cada nuevo chat dentro del mismo `TAG` (ej. `[DOCS] 00`, `[DOCS] 01`, `[DOCS] 02`...). Da el orden relativo de los chats de un mismo tema sin depender de la fecha que muestra la interfaz.
- `estado` es `en proceso`, `cerrado` o `bloqueado`, actualizado a mano cuando cambia.

### Regla "un chat = una unidad de trabajo"

Cada chat se abre para una única tarea concreta (un módulo, un bug, una revisión de
documentación) y se marca `cerrado` — dejando su entrada en `BITACORA.md` — cuando
esa tarea termina. Si surge un tema sin relación directa, se abre un chat nuevo en
vez de estirar uno existente.

### `BITACORA.md`

Registra el historial de sesiones con resultado concreto (decisión, cambio de
documentación o cambio de código) — no conversación sin resultado accionable. Vive
en la raíz del repositorio, versionada en Git junto a los demás `.md`. El formato de
entrada, los campos obligatorios y un ejemplo completo están en el encabezado del
propio `BITACORA.md`; no se duplican aquí.

**Política de archivado:** al superar aproximadamente 40-50 entradas (o dos-tres
meses de trabajo activo, lo que ocurra primero), archivar las entradas más antiguas
a `docs\bitacora\BITACORA_AAAA_S#.md` (por semestre), dejando en `BITACORA.md` solo
las entradas recientes y un índice de los archivos históricos al final. El archivado
es una tarea de mantenimiento explícita, nunca automática, y nunca borra historia.

### GitHub como backlog persistente (recomendado)

Un Issue de GitHub por módulo (M0–M5, más uno de infraestructura y uno de
documentación), con checklist de tareas pendientes, referenciando en su descripción
los chats y entradas de `BITACORA.md` relevantes. Con esto quedan tres capas
complementarias, sin superposición:

| Herramienta | Responde a |
|---|---|
| `BITACORA.md` | ¿Qué pasó, en qué chat, y cuándo? |
| GitHub Issues/Project | ¿Cómo está cada módulo *ahora mismo*? |
| `RESUMEN.md` | ¿Qué existe realmente en el código, hoy? |

### Cadencia de revisión

Semanalmente, o cuando la lista de chats abiertos crezca sin control: revisar chats
sin cerrar, volcar pendientes a Issues de GitHub si no lo están, y confirmar que
`BITACORA.md` y `RESUMEN.md` reflejan la realidad del código.

## Sincronización obligatoria entre AGENTS.md, CLAUDE.md, RESUMEN.md y BITACORA.md

Todo cambio que afecte versionado, estructura de carpetas, permisos de ejecución de Claude Code o manejo de errores debe revisarse contra los cuatro archivos (`AGENTS.md`, `CLAUDE.md`, `RESUMEN.md`, `BITACORA.md`) **en la misma tarea**, no en una tarea aparte. No alcanza con editar uno solo y asumir que los demás siguen vigentes. Estos cuatro son los únicos archivos de gobernanza con vigencia normativa; `docs\PLAN_TRABAJO.md` es un archivo histórico y no forma parte de este esquema de sincronización.

- `AGENTS.md` es la fuente de verdad para reglas de trabajo (versionado, permisos, manejo de errores, modos, convención de chats, criterios de aceptación).
- `RESUMEN.md` es la fuente de verdad para el estado técnico real (versión activa, módulos existentes, máquina de estados concreta, rutas de salida).
- `CLAUDE.md` no debe duplicar contenido de los otros dos: solo resume el alcance de Claude Code y remite a `AGENTS.md` y `RESUMEN.md` para el detalle.
- `BITACORA.md` es la fuente de verdad del historial: toda sesión que cierre con una decisión, cambio de código o cambio de documentación debe dejar su entrada ahí antes de considerarse terminada.

Si una tarea cambia algo que estos archivos mencionan (ej. nombres de carpetas, política de ejecución, esquema de versionado), Claude Code debe actualizar los que correspondan antes de dar la tarea por terminada, y dejarlo explícito en el resumen final de cambios.

## Criterios de aceptación generales

Una versión está terminada solo si:

- respeta la raíz obligatoria del proyecto;
- respeta la política de versionado (sufijo de 4 dígitos, paquete o sufijo de assets de 2 dígitos, según corresponda);
- respeta la política de manejo de errores (aislamiento por fila vs. aborto sistémico);
- deja evidencia auditable y logs revisables cuando se ejecuten flujos RPA;
- mantiene explícita la máquina de estados y el umbral de confianza (0.90);
- no introduce clicks ciegos ni coordenadas hardcodeadas;
- no depende de suposiciones visuales no verificadas;
- si tocó versionado, estructura, permisos de ejecución o manejo de errores, dejó los `.md` correspondientes sincronizados (ver sección anterior);
- dejó su entrada correspondiente en `BITACORA.md` si produjo una decisión o cambio real.

## Criterio anti-gambling

Toda acción operativa debe estar justificada por:

```text
estado detectado
confianza de detección
acción permitida
estado esperado posterior
evidencia generada
```

Si no hay evidencia y umbral de certeza aceptable, no hay acción operativa. Claude Code sí puede programar y ajustar el código necesario para construir esa lógica, pero no la ejecuta.

## Instrucción final para Claude Code

Antes de actuar, Claude Code debe entender:

```text
qué pide el usuario;
qué archivo debe crear, modificar o eliminar;
qué criterio de aceptación aplicará;
qué pruebas o inspecciones debería sugerir (sin ejecutarlas él mismo).
```

Si falta información técnica indispensable, debe pedir el dato mínimo necesario en lugar de asumir. Si la tarea es clara, debe implementar directamente, sin pedir snapshot ni confirmaciones redundantes — y sin ejecutar nada localmente.
