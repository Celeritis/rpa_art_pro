# RESUMEN TÉCNICO — rpa_art_pro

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
- **pygetwindow** — detección de ventanas activas

La ejecución real está pensada exclusivamente para Windows con el cliente X2Go
abierto y el ERP visible en pantalla.

---

## Evolución por versiones

El proyecto sigue un esquema de versiones incrementales con sufijo numérico
(`0000`, `0001`, `0002`). Cada versión es aditiva y no destruye las anteriores.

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

### Versión 0002 — base segura modular (paquete `rpa_0002/`)

`actualizar_art_pro_rpa_0002.py` + paquete `rpa_0002/`

- Refactorización completa en módulos con responsabilidades separadas.
- **No captura pantalla, no mueve el mouse, no presiona teclas.**
- Sirve como base de validación, integración continua y construcción incremental.
- Modos permitidos: `validate` y `simulate` únicamente.

---

## Estructura del paquete `rpa_0002/`

```
rpa_0002/
├── __init__.py
├── models.py          # Tipos de datos: Mode, ExitCode, CsvRecord, InteractionAction, ProjectPaths
├── config.py          # Carga y validación estricta del JSON de configuración
├── paths.py           # Resolución de rutas dentro de la raíz del proyecto
├── safety.py          # Política de modos permitidos y adaptadores bloqueados/noop
├── interaction_map.py # Carga y validación del mapa declarativo de interacciones
├── input_csv.py       # Lectura y normalización del CSV de entrada
├── perception.py      # Adaptador de percepción (baseline: sin captura GUI en 0002)
├── audit.py           # Logger de auditoría: events.jsonl + resultado.csv por ejecución
└── runner.py          # Orquestador principal del flujo
```

### Responsabilidad de cada módulo

| Módulo | Función |
|---|---|
| `models.py` | Define los tipos canónicos del dominio: modos de ejecución, códigos de salida, registros CSV, acciones de interacción, rutas del proyecto |
| `config.py` | Carga `rpa_config_0002.json`, valida todas las claves obligatorias y los invariantes de seguridad (mouse/teclado deshabilitados, `production_armed=false`) |
| `paths.py` | Resuelve rutas relativas a la raíz del proyecto; impide path traversal fuera de la raíz |
| `safety.py` | `enforce_mode_policy` bloquea `semiautomatico` y `produccion`; `BlockedActionAdapter` lanza excepción ante cualquier acción física; `NoOpActionAdapter` registra sin ejecutar |
| `interaction_map.py` | Carga y valida `interaction_map_0002.json`: versión, coordinate_space, targets con coordenadas enteras, acciones con `enabled=false` obligatorio |
| `input_csv.py` | Lee el CSV de entrada delimitado por `;`, normaliza texto (unicode NFC, mayúsculas, sin acentos), devuelve lista de `CsvRecord` |
| `perception.py` | En 0002 devuelve siempre `S_BASELINE_PERCEPTION_NOT_IMPLEMENTED` con confianza 0 — la percepción GUI real se agrega en versiones posteriores |
| `audit.py` | Crea por ejecución un directorio con `run_id` único, escribe `events.jsonl` y `resultado.csv`; imprime cada evento en consola |
| `runner.py` | Orquesta la secuencia completa: cargar config → resolver rutas → verificar política → cargar mapa → auditar → leer CSV → percibir → iterar filas |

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

Regla de transición (definida para versiones futuras):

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

## Flujo de ejecución (versión 0002)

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
están vacías por diseño; se poblará en versiones futuras.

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

### Preparar el archivo de entrada

Colocar el archivo `actualizar-art-pro.xlsx` (o `.csv`) en la carpeta
`entrada/`. El CSV debe tener columnas `Codigo` y `Art.Pro.` separadas por `;`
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
logs/<run_id>/
  events.jsonl     ← log estructurado de todos los eventos (timestamp, estado, detalle)
output/<run_id>/
  resultado.csv    ← una fila por artículo procesado (código, art_pro, resultado, detalle)
evidence/<run_id>/
  *.png            ← capturas de pantalla por estado (versiones 0001+ con GUI)
```

---

## Invariantes de seguridad (versión 0002)

- `allow_mouse_actions = false` — ningún click se ejecuta
- `allow_keyboard_actions = false` — ninguna tecla se envía
- `production_armed = false` — producción no habilitada
- Todas las acciones en el mapa tienen `enabled = false`
- No se captura pantalla completa del escritorio
- No hay fallback a globals de Python para eludir la política
- Los modos `semiautomatico` y `produccion` lanzan `PolicyBlockedError` (exit 30)
