# Diseño 0001

## 1. Objetivo

Definir una base clara para el agente RPA de `Art.Pro.` con una estructura verificable, sin acciones a ciegas y con separación explícita entre percepción, decisión, acción, verificación y auditoría. Este diseño apunta a que la versión inicial sea auditables, repetible y segura para operación en Windows/x2Go/ERP.

## 2. Archivos propuestos

- `actualizar_art_pro_rpa_0001.py`
- `calibrar_coordenadas_0001.py`
- `capturar_pantalla_0001.py`
- `rpa_config_0001.json`
- `instalar_dependencias_0001.bat`
- `ejecutar_agente_simulacion_0001.bat`
- `ejecutar_agente_semiautomatico_0001.bat`
- `ejecutar_agente_produccion_0001.bat`
- `capturar_pantalla_0001.bat`
- `calibrar_coordenadas_0001.bat`
- `tests/test_estado_maquina_0001.py`
- `tests/test_config_0001.py`
- `logs/`
- `evidencias/`

## 3. Validaciones

- Validar que la configuración apunte solo a la raíz `C:\PreciosERP\rpa_art_pro`.
- Validar que el flujo no avance si la confianza de detección es menor a `0.90`.
- Validar que cada transición tenga estado de origen, precondición visual, acción permitida, estado esperado y evidencia obligatoria.
- Validar que los modos de simulación, semiautomático y producción estén explícitamente separados.
- Validar que no existan acciones irreversibles sin confirmación humana en semiautomático.
- Validar que la versión propuesta no dependa de clicks por tanteo ni de esperas como sustituto de verificación.

## 4. Pruebas

- Prueba de carga de configuración.
- Prueba de integridad de estados y transiciones.
- Prueba de umbral mínimo de confianza.
- Prueba de generación de log ante estado no confiable.
- Prueba de escritura de evidencia en simulación.
- Prueba de rechazo de producción cuando no existan condiciones previas de seguridad.

## 5. Criterios de aceptación

- El diseño conserva intactas las versiones previas.
- La nueva versión usa sufijo simple `_0001`.
- La máquina de estados queda explícita y verificable.
- La simulación no ejecuta acciones destructivas.
- Las evidencias y los logs quedan previstos desde el inicio.
- No se introducen clicks ciegos ni decisiones por suposición visual.
- No se habilita producción sin autorización explícita.

## 6. Riesgos fuera de alcance

- Variaciones visuales del ERP que requieran reentrenar o recalibrar detección.
- Fallas de red, rendimiento de x2Go o latencia remota.
- Diferencias entre entornos de usuario, resolución o escalado de pantalla.
- Cambios funcionales del ERP no contemplados en este diseño.
- Automatización de producción sin validación manual previa.

