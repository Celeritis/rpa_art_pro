# Contrato de la base 0002

## Estado de la versión

La versión `0002` es una base segura de configuración, validación, lectura de CSV,
auditoría por ejecución y mapa declarativo de interacciones.

No captura pantalla, no localiza x2Go y no ejecuta acciones de mouse o teclado.

## Mapa de interacción

`interaction_map_0002.json` es la única ubicación futura para targets relativos al
viewport del ERP y acciones atómicas declarativas. En la base `0002` sus colecciones
`targets` y `actions` permanecen vacías por diseño.

No se admiten coordenadas absolutas de escritorio. Toda coordenada futura deberá estar
referida al viewport dinámico del ERP y validada antes de cualquier ejecución.

## Modos

- `validate`: valida configuración, rutas y mapa JSON; no requiere CSV ni GUI.
- `simulate`: valida y lee el CSV, genera auditoría y resultados sin GUI ni acciones físicas.
- `semiautomatico`: bloqueado.
- `produccion`: bloqueado.

## Invariantes de seguridad

- `allow_mouse_actions=false`
- `allow_keyboard_actions=false`
- `production_armed=false`
- cada acción declarada debe tener `enabled=false`
- no existe fallback a Python global
- no se captura pantalla completa
