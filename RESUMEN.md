# RESUMEN TÉCNICO — rpa_art_pro

> Este archivo describe el estado técnico real del proyecto. Las reglas de trabajo,
> permisos de Claude Code, versionado, convención de chats y criterios de aceptación
> están en `AGENTS.md`. El historial de sesiones que produjo cada cambio está en
> `BITACORA.md`.

## Qué hace el agente

`rpa_art_pro` es un agente RPA (Robotic Process Automation) que automatiza la
actualización del campo **Art.Pro.** en un ERP legacy accedido via X2Go (sesión
gráfica remota desde Windows). Su objetivo es leer una lista de artículos desde
un archivo CSV/XLSX de entrada y actualizar el campo correspondiente en la
pantalla del ERP, artículo por artículo, sin intervención manual.

El agente opera sobre pantallas reales de Windows usando:

- **pyautogui** — control de mouse y teclado
- **Pillow + OpenCV** — captura y procesamiento de imágenes
- **pytesseract** — OCR sobre regiones específicas de la pantalla
- **pygetwindow** — detección de ventanas nativas de Windows (no aplica a la ventana
  X2Go/ERP en sí, que es una ventana X11 renderizada dentro de X2Go y no un objeto de
  ventana nativo; su detección se resuelve por template matching, no por
  `pygetwindow` — ver módulo `window_manager.py` más abajo)

La ejecución real está pensada exclusivamente para Windows con el cliente X2Go
abierto y el ERP visible en pantalla.

---

## Evolución por versiones

El proyecto sigue un esquema de versiones incrementales con sufijo numérico
(`0000`, `0001`, `0002`). Cada versión es aditiva y no destruye las anteriores.
Ver `AGENTS.md` → "Política de versionado" para la regla general (sufijo de 4
dígitos para archivos sueltos, carpeta con el mismo sufijo cuando la versión es
modular, sufijo de 2 dígitos para assets de calibración).

### Versión 0000 — base de observación

`actualizar_art_pro_rpa_0000.py` + `rpa_config_0000.json`

- No ejecuta ninguna acción sobre el ERP.
- Lee el CSV de entrada, captura pantalla, aplica OCR y clasifica el estado
  visual del ERP por palabras clave en regiones fijas.
- Genera logs JSONL de eventos y CSV de resultados.
- Todos los modos de acción (`semiautomatico`, `produccion`) están bloqueados.

### Versión 0001 — anclaje visual dinámico

`actualizar_art_pro_rpa_0001.py`

- Introduce detección dinámica del ERP: en lugar de usar coordenadas absolutas,
  localiza en pantalla completa una imagen de plantilla (`anclaje_azul.PNG`) y
  calcula el viewport útil del ERP a partir de esa posición.
- Aplica OCR solo sobre el área recortada del ERP (evita ruido del escritorio).
- Implementa **circuit breaker**: si el ERP no se detecta en pantalla, aborta
  inmediatamente en lugar de operar a ciegas.
- Los modos `semiautomatico` y `produccion` siguen bloqueados hasta que las
  transiciones sean homologadas.

### Versión 0002 — base segura modular (paquete `rpa_0002\`)

`actualizar_art_pro_rpa_0002.py` + paquete `rpa_0002\`

El paquete `rpa_0002\` contiene dos capas que coexisten y se describen por
separado, porque tienen alcances y niveles de riesgo distintos:

**Capa de infraestructura** (base original de la versión 0002 — `models.py` a
`runner.py`):

- Refactorización completa en módulos con responsabilidades separadas.
- Esta capa, por sí sola, **no captura pantalla, no mueve el mouse, no presiona
  teclas.**
- Sirve como base de validación, integración continua y construcción incremental.
- Los modos `validate` y `simulate`, ejecutados vía `runner.py`, operan
  exclusivamente sobre esta capa.

**Capa funcional M0–M5** (incorporada dentro del mismo paquete, en construcción
activa — `config_manager.py` a `db_validator.py`):

- Módulos con responsabilidad operativa real: detección de ventana, navegación de
  menú, lectura de pantalla por OCR, entrada de datos, validación contra base de
  datos. Ver "Estructura del paquete" y "Módulos funcionales M0–M5" más abajo.
- A diferencia de la capa de infraestructura, estos módulos sí están diseñados
  para realizar operaciones reales de percepción visual (captura de pantalla y
  template matching) sobre la ventana X2Go/ERP, en la medida en que cada uno se
  va implementando.
- **Estado de integración (actual):** `window_manager.py` (M1) ya ejecuta
  detección real de la ventana X2Go por template matching, con un score de
  confianza real — pero **todavía no está conectado** al pipeline de
  `perception.py` / `runner.py`, que sigue devolviendo el placeholder
  `S_BASELINE_PERCEPTION_NOT_IMPLEMENTED` con confianza 0. Mientras esa
  integración no se complete, la afirmación "no captura pantalla" de la capa de
  infraestructura sigue siendo válida solo para el flujo `validate`/`simulate`
  que pasa por `runner.py` — no para `window_manager.py` ejecutado de forma
  aislada durante su propio desarrollo y calibración.
- El doble click de maximización de la ventana interior del ERP, dentro de
  `window_manager.py`, está **pendiente de resolución** (ver `BITACORA.md`).
- **Riesgo abierto a resolver antes de integrar M1 al `runner.py`:** definir
  explícitamente cómo se aplican los invariantes de seguridad
  (`allow_mouse_actions`, `allow_keyboard_actions`, umbral de confianza 0.90,
  política de modos) a los módulos M0–M5 una vez conectados al flujo principal.
  Hoy esa gobernanza está implementada únicamente para la capa de
  infraestructura (`safety.py`); los módulos M0–M5 aún no están sujetos a ella
  de forma automática porque todavía no forman parte del pipeline que
  `runner.py` orquesta.

---

## Estructura del paquete `rpa_0002/`

```
rpa_0002/
├── __init__.py
├── models.py           # Tipos de datos: Mode, ExitCode, CsvRecord, InteractionAction, ProjectPaths
├── config.py           # Carga y validación estricta del JSON de configuración
├── paths.py            # Resolución de rutas dentro de la raíz del proyecto
├── safety.py           # Política de modos permitidos y adaptadores bloqueados/noop
├── interaction_map.py  # Carga y validación del mapa declarativo de interacciones
├── input_csv.py        # Lectura y normalización del CSV de entrada
├── perception.py       # Adaptador de percepción (placeholder: aún sin conectar a M1)
├── audit.py            # Logger de auditoría: events.jsonl + resultado.csv por ejecución
├── runner.py           # Orquestador principal del flujo (capa de infraestructura)
├── config_manager.py   # M0 — carga y valida assets/ventana1_00.json
├── window_manager.py   # M1 — detección y maximización real de la ventana X2Go/ERP
├── menu_navigator.py   # M2 — navegación del árbol de menú del ERP
├── screen_reader.py    # M3 — OCR y detección de campos sobre el viewport del ERP
├── data_entry.py       # M4 — escritura de datos leídos del CSV de entrada
└── db_validator.py     # M5 — validación de lo escrito contra la BD, solo lectura
```

### Responsabilidad de cada módulo — capa de infraestructura

| Módulo | Función |
|---|---|
| `models.py` | Define los tipos canónicos del dominio: modos de ejecución, códigos de salida, registros CSV, acciones de interacción, rutas del proyecto |
| `config.py` | Carga `rpa_config_0002.json`, valida todas las claves obligatorias y los invariantes de seguridad (mouse/teclado deshabilitados, `production_armed=false`) |
| `paths.py` | Resuelve rutas relativas a la raíz del proyecto; impide path traversal fuera de la raíz |
| `safety.py` | `enforce_mode_policy` bloquea `semiautomatico` y `produccion`; `BlockedActionAdapter` lanza excepción ante cualquier acción física; `NoOpActionAdapter` registra sin ejecutar |
| `interaction_map.py` | Carga y valida `interaction_map_0002.json`: versión, coordinate_space, targets con coordenadas enteras, acciones con `enabled=false` obligatorio |
| `input_csv.py` | Lee el CSV de entrada delimitado por `;`, normaliza texto (unicode NFC, mayúsculas, sin acentos), devuelve lista de `CsvRecord` |
| `perception.py` | En 0002 devuelve siempre `S_BASELINE_PERCEPTION_NOT_IMPLEMENTED` con confianza 0 — pendiente de conectarse a `window_manager.py` (M1) |
| `audit.py` | Crea por ejecución un directorio con `run_id` único, escribe `events.jsonl` y `resultado.csv`; imprime cada evento en consola |
| `runner.py` | Orquesta la secuencia completa: cargar config → resolver rutas → verificar política → cargar mapa → auditar → leer CSV → percibir → iterar filas |

### Responsabilidad de cada módulo — capa funcional M0–M5

| Módulo | Función | Estado |
|---|---|---|
| `config_manager.py` (M0) | Carga y valida `assets/ventana1_00.json` (parámetros de ventana, interacción, calibración y OCR) | En desarrollo |
| `window_manager.py` (M1) | Detección y maximización de la ventana X2Go/ERP mediante template matching real, con score de confianza real | Detección funcional; maximización (doble click) pendiente; no integrado a `perception.py` |
| `menu_navigator.py` (M2) | Navegación del árbol de menú del ERP hasta la pantalla de edición de mercadería | Pendiente de implementación |
| `screen_reader.py` (M3) | OCR y detección de campos sobre el viewport del ERP | Pendiente de implementación |
| `data_entry.py` (M4) | Escritura de datos leídos del CSV de entrada, con demoras de resguardo de 2 segundos entre acciones | Pendiente de implementación |
| `db_validator.py` (M5) | Validación de los datos escritos contra la base de datos, en modo exclusivamente de lectura | Pendiente de implementación |

Flujo funcional objetivo de esta capa, una vez integrada:

```
M1 WindowManager → M2 MenuNavigator → M3 ScreenReader → M4 DataEntry → M5 DbValidator → AuditLogger
```

---

## Máquina de estados del ERP

Los estados representan pantallas distinguibles del ERP legacy. Se detectan
mediante OCR sobre regiones específicas del viewport y clasificación por
palabras clave con score ponderado.

| Estado | Pantalla del ERP |
|---|---|
| `S0_MENU_ARBOL_PRINCIPAL` | Menú árbol principal (antes de abrir Edita Mercadería) |
| `S1_GRILLA_EDITA_MERCADERIA` | Grilla de artículos en Edita Mercadería |
| `S2_VENTANA_FILTROS` | Ventana de filtros abierta |
| `S3_DIALOGO_DEFINICION_CAMPO_COD` | Diálogo para definir valor del campo Código |
| `S4_DIALOGO_CONFIRMACION` | Diálogo de confirmación (Sí/No/Aceptar) |
| `S7_DETALLE_MODIFICACION` | Ficha de detalle en modo modificación |
| `SX_PANTALLA_NEGRA_X2GO` | Pantalla negra de X2Go (sesión remota perdida/congelada) |
| `ERP_NO_ENCONTRADO` | No se detectó el anclaje visual del ERP en pantalla completa |

Regla de transición (definida para versiones futuras, a implementar en M2–M5):

```
estado_origen → precondicion_visual → accion_atomica → estado_destino_esperado
                                    ↓
                            timeout / accion_si_falla
                                    ↓
                     captura_antes + captura_despues + log_jsonl
```

Las transiciones reales del ERP (clicks y teclas) están declaradas en
`interaction_map_0002.json` con `enabled=false` y serán habilitadas una a una
en versiones posteriores bajo validación explícita.

---

## Manejo de errores

Ver `AGENTS.md` → "Manejo de errores" para el criterio general. Resumen aplicado
a la implementación actual:

- **Falla puntual de una fila** (ej. `SX_PANTALLA_NEGRA_X2GO` momentáneo resuelto,
  OCR ilegible en un campo puntual, dato de entrada inválido en esa fila): se
  registra en `events.jsonl`, se omite la fila, la corrida continúa. La fila queda
  reflejada con su estado de error en `resultado.csv`.
- **Falla sistémica** (`ERP_NO_ENCONTRADO`, `SX_PANTALLA_NEGRA_X2GO` persistente,
  configuración inválida): aborta toda la corrida (circuit breaker), sin reintentos
  automáticos.
- En la capa de infraestructura de la versión 0002 esta distinción todavía no
  aplica en la práctica: como `perception.py` siempre devuelve confianza 0
  (placeholder, sin GUI), cualquier fila simulada se registra como
  `SIMULADO_BASE_0002_SIN_ACCION` sin distinguir aún entre los dos niveles de
  falla. La distinción real se implementa recién cuando la capa M0–M5 (percepción
  GUI real) quede integrada al pipeline de `runner.py`.

---

## Flujo de ejecución (capa de infraestructura, versión 0002)

```
main() [actualizar_art_pro_rpa_0002.py]
  │
  ├── parse_args()          ← --config, --mode, --limit
  │
  └── run() [runner.py]
        │
        ├── load_config()           ← valida JSON + invariantes de seguridad
        ├── build_project_paths()   ← resuelve rutas relativas a la raíz
        ├── enforce_mode_policy()   ← bloquea semiautomatico/produccion
        ├── load_interaction_map()  ← valida JSON del mapa de interacciones
        ├── AuditLogger()           ← crea directorio de run_id + archivos de salida
        │
        ├── [modo validate] → log VALIDACION_OK → exit 0
        │
        └── [modo simulate]
              ├── read_input_csv()             ← lee y normaliza el CSV
              ├── BaselinePerceptionAdapter()  ← retorna estado placeholder
              └── iterar registros
                    ├── omitir si codigo vacío
                    ├── omitir si art_pro vacío
                    └── registrar SIMULADO_BASE_0002_SIN_ACCION
```

Este es el flujo vigente hoy. El flujo funcional M1→M2→M3→M4→M5→AuditLogger
(ver sección anterior) reemplazará al `BaselinePerceptionAdapter()` una vez
integrado, sin alterar el resto de la orquestación de `runner.py`.

Códigos de salida:

| Código | Significado |
|---|---|
| 0 | OK |
| 10 | Configuración inválida |
| 11 | CSV de entrada inválido |
| 30 | Modo bloqueado por política |
| 99 | Error interno inesperado |

---

## Mapa de interacciones (`interaction_map_0002.json`)

Archivo JSON que declara los targets (coordenadas relativas al viewport del ERP)
y las acciones atómicas (mouse/teclado). En la versión 0002 ambas colecciones
están vacías por diseño; se poblará en versiones futuras a medida que M2–M5 lo
requieran.

```json
{
  "version": "0002",
  "coordinate_space": {
    "name": "erp_viewport",
    "origin": "top_left",
    "unit": "px",
    "anchor_required": true
  },
  "targets": {},
  "actions": []
}
```

Invariantes del mapa:
- Todas las coordenadas son relativas al viewport del ERP (no absolutas de escritorio).
- Todas las acciones deben tener `enabled=false` en la versión 0002.
- Los kinds permitidos son `mouse` (con `button` y `clicks`) y `key` (con `key` ∈ `{enter, escape, tab}`).

---

## Ejecución local en Windows

### Requisitos previos

1. Python 3.10+ instalado en Windows.
2. Tesseract-OCR instalado en `C:\Program Files\Tesseract-OCR\tesseract.exe`.
3. Cliente X2Go abierto con el ERP visible en pantalla.
4. Clonar/copiar el proyecto en `C:\PreciosERP\rpa_art_pro`.

### Instalación de dependencias

```bat
cd /d C:\PreciosERP\rpa_art_pro
instalar_dependencias_0000.bat
```

El script crea un entorno virtual `.venv` e instala los paquetes de
`requirements.txt` (pyautogui, pillow, pytesseract, opencv-python, numpy, etc.).
`requirements-cloud.txt` es un subconjunto mínimo (`opencv-python`,
`pytesseract`) usado solo para evitar fallas de compilación de dependencias
gráficas en el contenedor Linux headless donde trabaja Claude Code — no se usa
para ejecución real del agente.

### Preparar el archivo de entrada

Colocar el archivo `actualizar-art-pro.xlsx` (o `.csv`) en la carpeta
`entrada\`. El CSV debe tener columnas `Codigo` y `Art.Pro.` separadas por `;`
con encoding `utf-8-sig`.

### Modos de ejecución disponibles

| Script `.bat` | Comando equivalente | Descripción |
|---|---|---|
| `ejecutar_agente_simulacion_0000.bat` | `--mode simulacion --limit 5` | Simula sin accionar el ERP (máximo 5 filas) |
| `ejecutar_agente_semiautomatico_0000.bat` | `--mode semiautomatico` | Bloqueado en versiones actuales |
| `ejecutar_agente_produccion_0000.bat` | `--mode produccion` | Bloqueado hasta homologación completa |

### Ejecución de la versión 0002 (validate/simulate)

```bat
rem Validar configuración y mapa sin leer CSV
py actualizar_art_pro_rpa_0002.py --config rpa_config_0002.json --mode validate

rem Simular recorrido completo del CSV sin GUI ni acciones físicas
py actualizar_art_pro_rpa_0002.py --config rpa_config_0002.json --mode simulate

rem Limitar a las primeras 10 filas
py actualizar_art_pro_rpa_0002.py --config rpa_config_0002.json --mode simulate --limit 10
```

### Utilidades de calibración y captura

```bat
capturar_pantalla_0000.bat          rem Captura instantánea de pantalla
calibrar_coordenadas_0000.bat       rem Muestra coordenadas del cursor en tiempo real
```

### Salidas generadas por cada ejecución

```
logs\<run_id>\
  events.jsonl     ← log estructurado de todos los eventos (timestamp, estado, detalle)
salida\<run_id>\
  resultado.csv    ← una fila por artículo procesado (código, art_pro, resultado, detalle)
evidencias\<run_id>\
  *.png            ← capturas de pantalla por estado (versiones 0001+ y capa M0–M5 con GUI real)
```

---

## Invariantes de seguridad (capa de infraestructura, versión 0002)

- `allow_mouse_actions = false` — ningún click se ejecuta
- `allow_keyboard_actions = false` — ninguna tecla se envía
- `production_armed = false` — producción no habilitada
- Todas las acciones en el mapa tienen `enabled = false`
- No se captura pantalla completa del escritorio
- No hay fallback a globals de Python para eludir la política
- Los modos `semiautomatico` y `produccion` lanzan `PolicyBlockedError` (exit 30)

Estos invariantes rigen hoy exclusivamente el flujo orquestado por `runner.py`
(capa de infraestructura). Extenderlos formalmente a la capa funcional M0–M5 es
un requisito pendiente antes de integrar `window_manager.py` (M1) al pipeline —
ver "Evolución por versiones" → Versión 0002 → capa funcional M0–M5.
