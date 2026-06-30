# AGENTS.md - RPA Art.Pro.

## Contexto operativo

Este proyecto se trabaja en Windows, dentro de la carpeta local:

```text
C:\PreciosERP\rpa_art_pro
```

La finalidad del proyecto es construir un agente RPA para Windows/x2Go/ERP que actualice el campo `Art.Pro.` mediante una máquina de estados verificable, con logs, evidencias y pruebas razonables.

En esta etapa el proyecto se trabaja **sin Git**. El control de cambios queda bajo responsabilidad directa del usuario.

El usuario administra por su cuenta:

- snapshots locales;
- backups externos;
- restauración manual ante errores;
- aprobación final de los cambios.

Codex no debe detener el trabajo para pedir snapshots o backups. Si el usuario solicita una tarea de programación, se asume que el respaldo necesario ya fue considerado por el usuario.

## Regla principal

El agente RPA nunca debe operar por tanteo.

Todo avance debe seguir el ciclo:

```text
percibir -> clasificar -> decidir -> actuar -> verificar -> registrar
```

Si el estado visual no puede identificarse con confianza suficiente, el flujo operativo del RPA debe detenerse y registrar evidencia. No se debe continuar con clicks, teclas o acciones sobre el ERP por suposición.

Esta regla limita la **operación real sobre el ERP**, no la programación. Codex puede crear, modificar y refactorizar código para implementar estas capacidades cuando la tarea lo indique.

## Modo de trabajo actual: implementación directa

Codex tiene permiso completo de lectura y escritura dentro de:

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
crear nuevas versiones;
actualizar documentación;
agregar pruebas;
modificar scripts .py, .bat, .json, .md y otros archivos del proyecto;
ejecutar comandos locales de inspección, validación, simulación, lint o tests no destructivos.
```

Codex debe aplicar directamente lo diseñado en el prompt del usuario, sin pedir confirmaciones redundantes, salvo que falte un dato técnico indispensable o que la instrucción sea ambigua de forma riesgosa.

El trabajo debe ser fluido: diseño en ChatGPT, ejecución local en Codex CLI.

## Política estricta: no usar Git

En esta etapa está prohibido usar Git.

No ejecutar, sugerir ni asumir los siguientes comandos:

```text
git init
git status
git add
git commit
git diff
git apply
git checkout
git reset
git restore
git clean
git branch
git merge
git rebase
```

No basar el flujo de trabajo en commits, ramas, staged changes ni historial Git.

La revisión de cambios debe hacerse con mecanismos locales de Windows, comparación de archivos o inspección directa.

## Política de versionado local

- Usar sufijo simple cuando se creen nuevas versiones:
  - `_0000`
  - `_0001`
  - `_0002`
  - `_0003`
- No usar nombres extensos para versiones.
- No crear nombres ambiguos como `final`, `nuevo`, `ok`, `corregido`, `test`, `copia`.
- Si existe `actualizar_art_pro_rpa_0000.py`, la siguiente versión evolutiva puede ser `actualizar_art_pro_rpa_0001.py`.
- Si existe `rpa_config_0000.json`, la siguiente versión evolutiva puede ser `rpa_config_0001.json`.
- Cuando la tarea indique modificar un archivo existente, Codex puede modificarlo directamente.
- Cuando la tarea indique crear una nueva versión, Codex debe crearla con el sufijo simple correspondiente.
- `AGENTS.md` puede actualizarse cuando el usuario lo pida explícitamente.

## Estructura del proyecto

La estructura base esperada es:

```text
C:\PreciosERP\rpa_art_pro
│
├─ entrada\
├─ salida\
├─ evidencias\
├─ logs\
├─ docs\
├─ tests\
│
├─ actualizar_art_pro_rpa_0000.py
├─ calibrar_coordenadas_0000.py
├─ capturar_pantalla_0000.py
├─ rpa_config_0000.json
├─ requirements.txt
├─ instalar_dependencias_0000.bat
├─ ejecutar_agente_simulacion_0000.bat
├─ ejecutar_agente_semiautomatico_0000.bat
├─ ejecutar_agente_produccion_0000.bat
├─ capturar_pantalla_0000.bat
├─ calibrar_coordenadas_0000.bat
└─ AGENTS.md
```

Las carpetas tienen esta función:

```text
entrada\       CSV de entrada.
salida\        resultados finales o exportables.
evidencias\    capturas de pantalla y pruebas visuales.
logs\          logs CSV, JSONL o TXT.
docs\          documentación técnica.
tests\         pruebas automatizadas o semiautomatizadas.
```

## Raíz obligatoria del proyecto

Toda ruta interna debe apuntar a:

```text
C:\PreciosERP\rpa_art_pro
```

No usar rutas antiguas como:

```text
C:\PreciosERP\entrada
C:\PreciosERP\salida
C:\PreciosERP\evidencias
C:\PreciosERP\logs
```

Las rutas correctas son:

```text
C:\PreciosERP\rpa_art_pro\entrada
C:\PreciosERP\rpa_art_pro\salida
C:\PreciosERP\rpa_art_pro\evidencias
C:\PreciosERP\rpa_art_pro\logs
```

## Reglas no negociables de seguridad RPA

Estas reglas aplican a la **ejecución operativa sobre el ERP**, no a la programación de archivos.

- No ejecutar producción sobre el ERP salvo pedido explícito del usuario.
- No ejecutar `ejecutar_agente_produccion_0000.bat` salvo autorización explícita.
- No hacer clicks o teclas reales sobre el ERP salvo pedido explícito del usuario.
- No accionar sobre el ERP si el estado de pantalla no fue identificado con confianza suficiente.
- No asumir que una pantalla está visible sin evidencia.
- No usar coordenadas nuevas sin justificar cómo fueron calibradas.
- No seguir una secuencia de clicks por tanteo.
- No usar tiempos de espera como sustituto de verificación de estado.
- No crear dependencias nuevas sin justificar su necesidad.
- No mezclar percepción, decisión y acción en una única función monolítica.
- No avanzar en modo operativo real si faltan logs, evidencias o criterio de aceptación.

Codex sí puede programar, refactorizar, crear funciones, agregar estados, preparar transiciones, editar configuraciones, generar pruebas y ejecutar simulaciones no destructivas para implementar estas reglas.

## Máquina de estados

La arquitectura objetivo debe separar claramente:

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

## Umbral de confianza

Salvo instrucción explícita distinta, usar como criterio inicial:

```text
confianza mínima: 0.90
```

Si la confianza es menor que `0.90`, el agente operativo debe:

```text
1. detener el flujo;
2. guardar captura;
3. registrar log;
4. informar el estado como no confiable;
5. no ejecutar acciones sobre la pantalla.
```

## Modos permitidos

### Modo implementación directa

Es el modo normal de trabajo con Codex CLI.

Permitido:

- leer archivos;
- analizar estructura;
- editar archivos;
- crear archivos nuevos;
- crear versiones nuevas;
- modificar documentación;
- agregar o modificar pruebas;
- ejecutar pruebas locales;
- ejecutar scripts de simulación no destructivos;
- ejecutar comandos de inspección local;
- informar resultados de forma breve y verificable.

Prohibido:

- usar Git;
- ejecutar producción sobre ERP sin orden explícita;
- hacer clicks o teclas reales sobre ERP sin orden explícita;
- ocultar errores;
- afirmar que algo fue probado si no fue probado.

### Modo auditoría

Permitido:

- leer archivos;
- analizar estructura;
- detectar riesgos;
- proponer plan;
- listar archivos que deberían modificarse.

En modo auditoría, si el usuario pide solo diagnóstico, no editar archivos.

### Modo simulación

Permitido:

- ejecutar scripts de simulación;
- validar estructura;
- validar CSV;
- generar logs;
- generar evidencias no destructivas.

Prohibido:

- guardar cambios en ERP;
- accionar a ciegas;
- saltar verificaciones de estado.

### Modo semiautomático

Permitido cuando el usuario lo pida explícitamente.

Debe requerir confirmación humana antes de cualquier acción irreversible sobre el ERP.

### Modo producción

Prohibido por defecto para la ejecución operativa sobre el ERP.

Solo puede ejecutarse cuando el usuario lo pida explícitamente y después de que él decida que están dadas las condiciones de respaldo, simulación y control.

## Comandos seguros

Instalar dependencias:

```bat
instalar_dependencias_0000.bat
```

Ejecutar simulación segura:

```bat
ejecutar_agente_simulacion_0000.bat
```

Capturar pantalla:

```bat
capturar_pantalla_0000.bat
```

Calibrar coordenadas:

```bat
calibrar_coordenadas_0000.bat
```

Ejecutar pruebas si existen:

```bat
pytest -q
```

## Revisión sin Git

Como no se usa Git, para revisar cambios se deben usar mecanismos locales.

Listar archivos modificados recientemente:

```powershell
Get-ChildItem "C:\PreciosERP\rpa_art_pro" -Recurse |
    Sort-Object LastWriteTime -Descending |
    Select-Object LastWriteTime, FullName -First 30
```

Comparar dos archivos puntuales:

```powershell
fc.exe "archivo_0000.py" "archivo_0001.py"
```

O usar PowerShell:

```powershell
Compare-Object `
    (Get-Content "archivo_0000.py") `
    (Get-Content "archivo_0001.py")
```

Buscar versiones nuevas:

```powershell
Get-ChildItem "C:\PreciosERP\rpa_art_pro" -Recurse -Filter "*_0001.*"
```

## Formato al terminar una modificación

Después de un cambio de programación, informar de forma breve:

```text
1. archivos creados;
2. archivos modificados;
3. archivos eliminados o renombrados, si los hubo;
4. dependencias agregadas, si las hubo;
5. comandos ejecutados;
6. pruebas realizadas;
7. pruebas pendientes;
8. riesgos residuales relevantes.
```

No afirmar que algo funciona si no fue probado.

Si no se ejecutó una prueba, decir explícitamente:

```text
No probado.
```

## Criterios de aceptación generales

Una versión está terminada solo si:

- respeta la raíz obligatoria del proyecto;
- respeta el versionado simple cuando corresponde;
- no rompe el modo simulación;
- deja evidencia auditable cuando se ejecuten flujos RPA;
- deja logs revisables cuando se ejecuten flujos RPA;
- mantiene explícita la máquina de estados;
- no introduce clicks ciegos;
- no ejecuta producción sin orden explícita;
- no usa Git;
- no depende de suposiciones visuales no verificadas.

## Criterio anti-gambling

Queda prohibido resolver el RPA mediante intentos repetidos.

No aceptar estrategias del tipo:

```text
click -> esperar -> click -> esperar -> si no funciona probar otra coordenada
```

Toda acción operativa debe estar justificada por:

```text
estado detectado
confianza de detección
acción permitida
estado esperado posterior
evidencia generada
```

Si no hay evidencia, no hay acción operativa.

Codex sí puede programar y ajustar el código necesario para construir esa lógica, siempre dentro de la carpeta del proyecto y sin Git.

## Instrucción final para Codex

Antes de actuar, Codex debe entender:

```text
qué pide el usuario;
qué archivo debe crear, modificar o eliminar;
qué criterio de aceptación aplicará;
qué pruebas o inspecciones locales ejecutará si corresponde.
```

Si falta información técnica indispensable, debe pedir el dato mínimo necesario en lugar de asumir.

Si la tarea es clara, debe implementar directamente, sin pedir snapshot ni confirmaciones redundantes.
