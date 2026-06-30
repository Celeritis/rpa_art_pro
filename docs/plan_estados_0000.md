# Plan de estados - versión 0000

Esta versión solo detecta y registra. No acciona.

## Estados iniciales declarados

| Estado | Significado | Acción permitida en 0000 |
|---|---|---|
| S0_MENU_ARBOL_PRINCIPAL | Menú árbol principal del ERP | Ninguna |
| S1_GRILLA_EDITA_MERCADERIA | Grilla de Edita Mercadería visible | Ninguna |
| S2_VENTANA_FILTROS | Ventana de filtros visible | Ninguna |
| S3_DIALOGO_DEFINICION_CAMPO_COD | Diálogo para valor de código | Ninguna |
| S4_DIALOGO_CONFIRMACION | Confirmación | Ninguna |
| S7_DETALLE_MODIFICACION | Detalle/modificación | Ninguna |
| SX_PANTALLA_NEGRA_X2GO | Pantalla negra x2Go | Stop |

## Regla futura

Ninguna transición puede agregarse sin:

```text
estado_origen
precondicion_visual
accion_atomica
estado_destino_esperado
timeout
accion_si_falla
captura_antes
captura_despues
log_jsonl
```
