# RPA Art.Pro. - versión inicial 0000

## Objetivo

Esta versión `0000` es el punto inicial seguro del proyecto `rpa_art_pro`.

Ruta operativa esperada:

```text
C:\PreciosERP\rpa_art_pro
```

Estructura esperada:

```text
C:\PreciosERP\rpa_art_pro
├─ entrada
├─ salida
├─ evidencias
├─ logs
├─ docs
├─ tests
├─ actualizar_art_pro_rpa_0000.py
├─ calibrar_coordenadas_0000.py
├─ capturar_pantalla_0000.py
├─ rpa_config_0000.json
├─ requirements_0000.txt
├─ ejecutar_agente_simulacion_0000.bat
├─ ejecutar_agente_semiautomatico_0000.bat
├─ ejecutar_agente_produccion_0000.bat
└─ AGENTS.md
```

## Principio de seguridad

La versión `0000` **no actualiza el ERP**. Es una base profesional para evitar automatización ciega.

Reglas de esta versión:

```text
1. No hace clicks de producción.
2. No asume la pantalla inicial.
3. No guarda cambios en ERP.
4. Lee el CSV real desde entrada\actualizar-art-pro.csv.
5. Valida estructura mínima del CSV.
6. Captura pantalla/evidencia si x2Go está visible.
7. Ejecuta OCR si Tesseract está instalado.
8. Clasifica pantalla con score de confianza.
9. Registra todo en logs y evidencias.
```

## Instalación

Desde PowerShell o CMD:

```bat
cd /d C:\PreciosERP\rpa_art_pro
instalar_dependencias_0000.bat
```

Si Tesseract no está instalado, el sistema igual puede ejecutar simulación y capturas, pero el OCR quedará registrado como no disponible.

Ruta esperada de Tesseract:

```text
C:\Program Files\Tesseract-OCR\tesseract.exe
```

## Ejecución segura inicial

```bat
ejecutar_agente_simulacion_0000.bat
```

Este modo:

- lee hasta 5 filas del CSV,
- captura pantalla si puede,
- intenta clasificar estado,
- genera logs,
- no acciona sobre el ERP.

## Captura manual

```bat
capturar_pantalla_0000.bat
```

Con OCR:

```bat
py capturar_pantalla_0000.py --config rpa_config_0000.json --ocr
```

## Calibración de coordenadas

```bat
calibrar_coordenadas_0000.bat
```

Use esto solo para medir y registrar coordenadas. No ejecuta clicks.

## Modo semiautomático y producción

En `0000`, estos modos están bloqueados por seguridad. El objetivo es que las versiones posteriores agreguen transiciones verificables:

```text
percibir -> clasificar estado -> acción atómica -> verificar transición -> auditar
```

## Criterio de aceptación de 0000

La versión se considera correcta si:

```text
1. Crea/verifica carpetas del proyecto.
2. Lee entrada\actualizar-art-pro.csv.
3. Genera CSV de resultado en logs.
4. Genera JSONL de eventos en logs.
5. Guarda captura en evidencias si pyautogui puede capturar.
6. No ejecuta ninguna acción destructiva.
```
