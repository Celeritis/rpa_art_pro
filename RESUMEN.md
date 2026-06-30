# RESUMEN TÉCNICO — rpa_art_pro

## ¿Qué hace?

`rpa_art_pro` es un agente RPA (Robotic Process Automation) diseñado para actualizar el campo **Art.Pro.** (artículo proveedor) en un sistema ERP accedido vía sesión remota x2Go en Windows. Lee un archivo CSV con los nuevos valores a cargar y, en su versión actual, los valida y registra sin ejecutar acciones físicas sobre la interfaz gráfica.

El proyecto está construido con un enfoque de **seguridad progresiva por versiones**: cada versión (`0000`, `0001`, `0002`) establece una base más sólida antes de habilitar la automatización real. La versión activa es la `0002`, que bloquea explícitamente todo movimiento de mouse y escritura de teclado.

---

## Organización del proyecto

```
rpa_art_pro/
│
├── actualizar_art_pro_rpa_0002.py   # Punto de entrada principal (CLI)
├── actualizar_art_pro_rpa_0000.py   # Versiones anteriores (referencia)
├── actualizar_art_pro_rpa_0001.py
│
├── rpa_0002/                        # Paquete principal de la versión activa
│   ├── __init__.py
│   ├── models.py        # Tipos de datos, enums (Mode, ExitCode, CsvRecord…)
│   ├── config.py        # Carga y validación estricta del JSON de configuración
│   ├── paths.py         # Resolución de rutas del proyecto
│   ├── safety.py        # Políticas de bloqueo de modos y acciones físicas
│   ├── runner.py        # Orquestador del flujo completo
│   ├── input_csv.py     # Lectura y validación del CSV de entrada
│   ├── interaction_map.py  # Carga del mapa de interacciones (targets/actions)
│   ├── perception.py    # Adaptador de percepción visual (stub en 0002)
│   └── audit.py         # Logger de auditoría (JSONL de eventos + CSV de resultados)
│
├── rpa_config_0002.json             # Configuración activa (modo, rutas, safety)
├── interaction_map_0002.json        # Mapa de coordenadas y acciones GUI (vacío en 0002)
│
├── entrada/
│   └── actualizar-art-pro.xlsx      # Plantilla del archivo de entrada (usar como CSV)
│
├── tests/                           # Suite pytest
│   ├── conftest.py
│   ├── test_config_0002.py
│   ├── test_interaction_map_0002.py
│   ├── test_runner_0002.py
│   └── test_safety_0002.py
│
├── docs/
│   ├── diseno_0001.md               # Diseño de la arquitectura de estados
│   ├── contrato_base_0002.md        # Contrato de la versión 0002
│   └── plan_estados_0000.md         # Plan de máquina de estados
│
├── *.bat                            # Scripts de ejecución para Windows
├── requirements.txt                 # Dependencias Python
├── pytest.ini                       # Configuración de pytest
└── README_OPERATIVO_0000.md         # Guía operativa inicial
```

---

## Arquitectura y flujo de ejecución

El flujo del runner (`rpa_0002/runner.py`) en modo `simulate`:

```
1. Cargar y validar configuración JSON
2. Verificar política de modos (enforce_mode_policy)
3. Cargar mapa de interacciones (interaction_map_0002.json)
4. Inicializar AuditLogger (crea carpetas logs/, salida/, evidencias/)
5. Leer y validar CSV de entrada
6. Ejecutar percepción baseline (stub — no captura pantalla en 0002)
7. Iterar filas del CSV:
   - Omitir filas con código o Art.Pro. vacío
   - Registrar resultado "SIMULADO_BASE_0002_SIN_ACCION" por fila
8. Escribir log de eventos (JSONL) y CSV de resultados
```

### Modos disponibles

| Modo           | Descripción                                              | Habilitado en 0002 |
|----------------|----------------------------------------------------------|--------------------|
| `validate`     | Solo valida config, rutas y mapa de interacciones        | Sí                 |
| `simulate`     | Lee CSV y registra sin ejecutar acciones GUI             | Sí                 |
| `semiautomatico` | Interacción asistida con confirmación humana           | No (bloqueado)     |
| `produccion`   | Ejecución completa y autónoma sobre el ERP              | No (bloqueado)     |

### Política de seguridad (versión 0002)

La configuración exige que los siguientes flags estén siempre en `false`:
- `safety.allow_mouse_actions`
- `safety.allow_keyboard_actions`
- `safety.production_armed`

Cualquier intento de usar modos `semiautomatico` o `produccion` lanza un `PolicyBlockedError`.

---

## Dependencias

```
pyautogui==0.9.54       # Control de mouse/teclado (preparado, no activo en 0002)
pyperclip==1.9.0        # Portapapeles
pygetwindow==0.0.9      # Gestión de ventanas de Windows
pillow>=10.0.0          # Procesamiento de imágenes
pytesseract>=0.3.10     # OCR (requiere Tesseract instalado en el sistema)
opencv-python>=4.8.0    # Visión por computadora para percepción de GUI
numpy>=1.24.0           # Operaciones numéricas
pytest>=8.0.0           # Suite de tests
```

> **Nota sobre Tesseract:** Si no está instalado, el OCR queda registrado como no disponible pero el agente puede ejecutar simulación normalmente.

---

## Cómo ejecutarlo

### Instalación (Windows)

```bat
cd C:\PreciosERP\rpa_art_pro
instalar_dependencias_0000.bat
```

O manualmente:

```bash
pip install -r requirements.txt
```

### Preparar el CSV de entrada

El archivo debe ubicarse en `entrada/actualizar-art-pro.csv` con codificación `utf-8-sig`, delimitador `;` y al menos las columnas:

| Columna     | Descripción              |
|-------------|--------------------------|
| `Codigo`    | Código interno del ítem  |
| `Art.Pro.`  | Artículo proveedor nuevo |
| `Descripcion` | (opcional)             |

### Ejecutar el agente

**Modo validación** (solo verifica config y rutas):
```bat
ejecutar_agente_simulacion_0000.bat
```
```bash
python actualizar_art_pro_rpa_0002.py --mode validate
```

**Modo simulación** (procesa CSV, genera logs, sin tocar ERP):
```bash
python actualizar_art_pro_rpa_0002.py --mode simulate
# Con límite de filas:
python actualizar_art_pro_rpa_0002.py --mode simulate --limit 5
```

**Configuración alternativa:**
```bash
python actualizar_art_pro_rpa_0002.py --config rpa_config_0002.json --mode simulate
```

### Ejecutar tests

```bash
pytest
```

### Salidas generadas

Cada ejecución crea una carpeta con `run_id` único dentro de:

```
logs/0002_YYYYMMDD_HHMMSS_XXXX/events.jsonl   # Eventos en formato JSONL
salida/0002_YYYYMMDD_HHMMSS_XXXX/resultado.csv # Resultado por fila del CSV
evidencias/0002_YYYYMMDD_HHMMSS_XXXX/          # (vacío en 0002, para capturas futuras)
```

---

## Estado del proyecto y hoja de ruta

La versión `0002` es una **base segura verificada**: estructura completa, tests, logging y políticas de bloqueo. Las versiones futuras agregarán de forma incremental:

- **0003:** Percepción GUI real (captura de pantalla + OCR/OpenCV para clasificar estado del ERP)
- **0004:** Mapa de interacciones con coordenadas calibradas y acciones atómicas
- **0005+:** Modo semiautomático con confirmación humana por transición
- **Producción:** Habilitada solo cuando todas las transiciones estén verificadas y el `interaction_map` esté completo
