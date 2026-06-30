# -*- coding: utf-8 -*-
"""
actualizar_art_pro_rpa_0001.py
Punto inicial seguro para agente RPA Art.Pro. con máquina de estados verificable.

Versión: 0001 - Refactorización por Anclaje Visual Dinámico y Circuit Breaker.
Ruta esperada del proyecto: C:\\PreciosERP\\rpa_art_pro

Principio operativo de esta versión:
- Detecta el ERP mediante la plantilla visual 'anclaje_azul.PNG' en pantalla completa.
- Delimita el área de trabajo interna del ERP de forma dinámica ante movimientos de ventana.
- Aplica OCR enfocado exclusivamente en la región útil para evitar lecturas erráticas.
- Bloquea la ejecución ante fallos repetidos de detección para evitar bucles infinitos.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import os
import sys
import time
import traceback
import unicodedata
import re
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

try:
    from PIL import Image, ImageStat
except Exception:  # pragma: no cover
    Image = None
    ImageStat = None

try:
    import pyautogui
except Exception:  # pragma: no cover
    pyautogui = None

try:
    import pygetwindow as gw
except Exception:  # pragma: no cover
    gw = None

try:
    import pytesseract
except Exception:  # pragma: no cover
    pytesseract = None


VERSION = "0001"


class Modo(str, Enum):
    SIMULACION = "simulacion"
    SEMIAUTOMATICO = "semiautomatico"
    PRODUCCION = "produccion"


class ResultadoFila(str, Enum):
    SIMULADO_SIN_ACCION = "SIMULADO_SIN_ACCION"
    BLOQUEADO_POR_SEGURIDAD = "BLOQUEADO_POR_SEGURIDAD"
    OMITIDO_CODIGO_VACIO = "OMITIDO_CODIGO_VACIO"
    OMITIDO_ARTPRO_VACIO = "OMITIDO_ARTPRO_VACIO"
    ERROR_VALIDACION_CSV = "ERROR_VALIDACION_CSV"
    ERROR_INTERFAZ_NO_DETECTADA = "ERROR_INTERFAZ_NO_DETECTADA"


@dataclass
class RegistroCSV:
    fila: int
    codigo: str
    art_pro: str
    descripcion: str = ""


@dataclass
class DeteccionPantalla:
    estado: str
    confianza: float
    detalle: str
    ocr_texto: str = ""
    captura: str = ""
    es_pantalla_negra: bool = False


def now_stamp() -> str:
    return dt.datetime.now().strftime("%Y%m%d_%H%M%S")


def now_iso() -> str:
    return dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def normalizar_texto(valor: Any) -> str:
    s = "" if valor is None else str(valor)
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    s = s.upper()
    s = s.replace("\n", " ").replace("\r", " ")
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def normalizar_codigo(valor: Any) -> str:
    s = normalizar_texto(valor)
    s = s.replace(" ", "").replace("|", "")
    return s.strip()


def cargar_config(path: Path) -> Dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(f"No existe el archivo de configuración: {path}")
    with path.open("r", encoding="utf-8") as f:
        cfg = json.load(f)
    return cfg


def resolve_path(text_path: str) -> Path:
    return Path(os.path.expandvars(text_path))


class AuditLogger:
    def __init__(self, output_root: Path):
        self.output_root = output_root
        self.log_dir = output_root / "logs"
        self.evidence_dir = output_root / "evidencias"
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.evidence_dir.mkdir(parents=True, exist_ok=True)
        stamp = now_stamp()
        self.csv_path = self.log_dir / f"rpa_art_pro_resultado_{VERSION}_{stamp}.csv"
        self.jsonl_path = self.log_dir / f"rpa_art_pro_eventos_{VERSION}_{stamp}.jsonl"
        with self.csv_path.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f, delimiter=";")
            writer.writerow([
                "fecha_hora", "version", "fila_csv", "codigo", "art_pro",
                "resultado", "detalle", "captura"
            ])

    def event(self, estado: str, detalle: str, extra: Optional[Dict[str, Any]] = None) -> None:
        payload = {
            "fecha_hora": now_iso(),
            "version": VERSION,
            "estado": estado,
            "detalle": detalle,
        }
        if extra:
            payload.update(extra)
        with self.jsonl_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(payload, ensure_ascii=False) + "\n")
        print(f"[{payload['fecha_hora']}] {estado}: {detalle}")

    def row(self, reg: RegistroCSV, resultado: ResultadoFila, detalle: str, captura: str = "") -> None:
        with self.csv_path.open("a", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f, delimiter=";")
            writer.writerow([
                now_iso(), VERSION, reg.fila, reg.codigo, reg.art_pro,
                resultado.value, detalle, captura
            ])


def asegurar_carpetas(cfg: Dict[str, Any], logger: AuditLogger) -> None:
    carpetas = cfg.get("folders", {})
    for nombre, ruta in carpetas.items():
        p = resolve_path(ruta)
        p.mkdir(parents=True, exist_ok=True)
        logger.event("PRECHECK_CARPETA", f"{nombre}: {p}")


def leer_csv(cfg: Dict[str, Any]) -> List[RegistroCSV]:
    csv_cfg = cfg.get("csv", {})
    input_csv = resolve_path(cfg["input_csv"])
    delimiter = csv_cfg.get("delimiter", ";")
    encoding = csv_cfg.get("encoding", "utf-8-sig")
    required = csv_cfg.get("required_columns", ["Codigo", "Art.Pro."])

    if not input_csv.exists():
        raise FileNotFoundError(f"No existe el CSV de entrada: {input_csv}")

    registros: List[RegistroCSV] = []
    with input_csv.open("r", encoding=encoding, newline="") as f:
        reader = csv.DictReader(f, delimiter=delimiter)
        fieldnames = reader.fieldnames or []
        faltantes = [col for col in required if col not in fieldnames]
        if faltantes:
            raise ValueError(f"El CSV no contiene columnas requeridas: {faltantes}. Columnas leídas: {fieldnames}")
        for i, row in enumerate(reader, start=2):
            registros.append(RegistroCSV(
                fila=i,
                codigo=normalizar_codigo(row.get("Codigo", "")),
                art_pro=normalizar_codigo(row.get("Art.Pro.", "")),
                descripcion=str(row.get("Descripcion", "") or "").strip(),
            ))
    return registros


def detectar_region_erp_dinamica(logger: AuditLogger, cfg: Dict[str, Any]) -> Optional[Tuple[int, int, int, int]]:
    """
    Estrategia Versión 0001: Busca en la pantalla completa la plantilla del botón azul de anclaje.
    Calcula dinámicamente las coordenadas del área de trabajo interna del ERP remoto.
    """
    if pyautogui is None:
        logger.event("ERROR_HERRAMIENTA", "pyautogui no disponible.")
        return None

    # Se obtiene la ruta de la plantilla desde la config o por defecto
    ocr_cfg = cfg.get("ocr", {})
    nombre_anclaje = ocr_cfg.get("template_anclaje", "anclaje_azul.PNG")
    ruta_anclaje = Path("evidencias") / nombre_anclaje

    if not ruta_anclaje.exists():
        # Fallback al directorio raíz si no está en evidencias
        ruta_anclaje = Path(nombre_anclaje)
        if not ruta_anclaje.exists():
            logger.event("ERROR_ANCLAJE_FALTA", f"No se encuentra la imagen de plantilla: {nombre_anclaje}")
            return None

    try:
        # Buscamos el patrón visual con un 80% de tolerancia por compresión de X2Go
        box = pyautogui.locateOnScreen(str(ruta_anclaje), confidence=0.8)
        
        if box is None:
            return None
            
        # Calibración matemática basada en la geometría de la interfaz legacy
        area_x = int(box.left + 15)   # Desplazamiento horizontal para evadir el marco gris externo
        area_y = int(box.top + 55)    # Desplazamiento vertical para evadir barra de título y menús superiores
        area_ancho = int(ocr_cfg.get("area_ancho", 390))  # Ancho de la caja blanca del menú
        area_alto = int(ocr_cfg.get("area_alto", 500))    # Alto de la caja blanca del menú
        
        region_util = (area_x, area_y, area_ancho, area_alto)
        return region_util

    except Exception as exc:
        logger.event("ERROR_LOCALIZACION_ANCLAJE", f"Excepción al buscar anclaje: {exc}")
        return None


def es_pantalla_negra(path: Path, cfg: Dict[str, Any]) -> bool:
    if Image is None or ImageStat is None:
        return False
    img = Image.open(path).convert("L")
    stat = ImageStat.Stat(img)
    mean = stat.mean[0]
    threshold = float(cfg.get("timing", {}).get("black_mean_threshold", 20))
    return mean < threshold


def extraer_ocr(path: Path, cfg: Dict[str, Any], logger: AuditLogger) -> str:
    ocr_cfg = cfg.get("ocr", {})
    if not ocr_cfg.get("enabled", True):
        return ""
    if pytesseract is None:
        logger.event("OCR_NO_DISPONIBLE", "pytesseract no está instalado o no pudo importarse.")
        return ""
    tesseract_cmd = ocr_cfg.get("tesseract_cmd")
    if tesseract_cmd and Path(tesseract_cmd).exists():
        pytesseract.pytesseract.tesseract_cmd = tesseract_cmd

    if Image is None:
        return ""
    try:
        img = Image.open(path)
        lang = ocr_cfg.get("lang", "spa") # Cambiado a español por defecto para el menú del ERP
        psm = int(ocr_cfg.get("psm_block", 6))
        texto = pytesseract.image_to_string(img, lang=lang, config=f"--psm {psm}")
        if ocr_cfg.get("save_ocr_text", True):
            txt_path = path.with_suffix(".ocr.txt")
            txt_path.write_text(texto, encoding="utf-8")
        return texto
    except Exception as exc:
        logger.event("ERROR_OCR", f"OCR falló: {exc}")
        return ""


def clasificar_pantalla(cfg: Dict[str, Any], logger: AuditLogger) -> DeteccionPantalla:
    """
    Clasifica la pantalla basándose únicamente en el área recortada mediante anclaje dinámico.
    """
    if pyautogui is None:
        return DeteccionPantalla("SIN_CAPTURA", 0.0, "Pyautogui no disponible")

    # Localizar la ventana del ERP dinámicamente mediante patrón visual
    region_erp = detectar_region_erp_dinamica(logger, cfg)
    
    if region_erp is None:
        logger.event("ANCLAJE_NO_ENCONTRADO", "No se detectó el ERP en pantalla completa (X2Go oculto o cerrado).")
        return DeteccionPantalla("ERP_NO_ENCONTRADO", 0.0, "La interfaz gráfica del ERP no pudo ser localizada.")

    try:
        # Capturamos EXCLUSIVAMENTE el cuadrante blanco útil mapeado
        img = pyautogui.screenshot(region=region_erp)
    except Exception as exc:
        logger.event("ERROR_CAPTURA_REGION", f"No se pudo recortar la región del ERP: {exc}")
        return DeteccionPantalla("ERROR_CAPTURA", 0.0, str(exc))

    stamp = now_stamp()
    captura_path = logger.evidence_dir / f"erp_region_{VERSION}_{stamp}.png"
    img.save(captura_path)

    # Validación de pantalla muerta / congelada
    if es_pantalla_negra(captura_path, cfg):
        return DeteccionPantalla("SX_PANTALLA_NEGRA_X2GO", 1.0, "Área interna negra detectada", captura=str(captura_path), es_pantalla_negra=True)

    # Procesamiento del OCR limpio (libre de fondos de escritorio y artefactos de barra de tareas)
    texto = extraer_ocr(captura_path, cfg, logger)
    texto_norm = normalizar_texto(texto)
    
    mejor_estado = "ESTADO_NO_IDENTIFICADO"
    mejor_score = 0.0
    mejor_detalle = "Texto extraído sin coincidencias parametrizadas."

    for st in cfg.get("states", []):
        any_kw = [normalizar_texto(k) for k in st.get("keywords_any", [])]
        all_kw = [normalizar_texto(k) for k in st.get("keywords_all", [])]
        any_hits = [k for k in any_kw if k and k in texto_norm]
        all_hits = [k for k in all_kw if k and k in texto_norm]

        score_any = len(any_hits) / max(len(any_kw), 1) if any_kw else 0.0
        score_all = 1.0 if not all_kw or len(all_hits) == len(all_kw) else 0.0
        score = round((0.70 * score_any) + (0.30 * score_all), 3)
        if score > mejor_score:
            mejor_score = score
            mejor_estado = st.get("id", "ESTADO_SIN_ID")
            mejor_detalle = f"Hits any={any_hits}; all={all_hits}"

    det = DeteccionPantalla(
        estado=mejor_estado,
        confianza=mejor_score,
        detalle=mejor_detalle,
        ocr_texto=texto,
        captura=str(captura_path),
        es_pantalla_negra=False,
    )
    logger.event("DETECCION_PANTALLA", f"{det.estado} confianza={det.confianza} - {det.detalle}", {"captura": det.captura})
    return det


def validar_modo(mode_text: str) -> Modo:
    try:
        return Modo(mode_text.lower().strip())
    except Exception:
        raise ValueError("Modo inválido. Usar: simulacion, semiautomatico o produccion.")


def preflight(cfg: Dict[str, Any], modo: Modo, logger: AuditLogger) -> List[RegistroCSV]:
    logger.event("INICIO_PREFLIGHT", f"Versión {VERSION}; modo={modo.value}")
    asegurar_carpetas(cfg, logger)

    registros = leer_csv(cfg)
    logger.event("CSV_OK", f"Registros leídos: {len(registros)}")

    # Verificación inicial de presencia de interfaz gráfica
    region_inicial = detectar_region_erp_dinamica(logger, cfg)
    requiere = cfg.get("window", {}).get(f"require_visible_for_{modo.value}", False)
    
    if region_inicial is None:
        msg = "No se detectó el anclaje visual del ERP legacy en pantalla completa."
        if requiere:
            raise RuntimeError(msg + " Este modo requiere la interfaz expuesta obligatoriamente.")
        logger.event("ADVERTENCIA_PREFLIGHT_VISION", msg + " Se permite continuar en simulación a ciegas.")
    else:
        logger.event("VISION_PREFLIGHT_OK", f"ERP localizado en pre-chequeo. Origen: X={region_inicial[0]}, Y={region_inicial[1]}")

    return registros


def ejecutar_simulacion(cfg: Dict[str, Any], logger: AuditLogger, registros: List[RegistroCSV], limit: Optional[int]) -> int:
    # Máquina de estados visual de control previa
    det = clasificar_pantalla(cfg, logger)
    min_conf = float(cfg.get("min_state_confidence", 0.75)) # Reducido levemente para tolerar fuentes X11 remotas
    
    # CIRCUIT BREAKER ACTIVO: Si el ERP no está abierto, frena el agente drásticamente
    if det.estado == "ERP_NO_ENCONTRADO":
        logger.event("CIRCUIT_BREAKER_TRIGGERED", "Fallo crítico: El ERP no está visible. Abortando simulación para evitar bucles.")
        for reg in registros[:limit] if limit else registros:
            logger.row(reg, ResultadoFila.ERROR_INTERFAZ_NO_DETECTADA, "El agente está ciego; la interfaz visual no fue localizada.")
        return 2

    if det.confianza < min_conf and det.estado != "SX_PANTALLA_NEGRA_X2GO":
        logger.event("ADVERTENCIA_ESTADO_INCIERTO", f"Confianza {det.confianza} menor que mínimo {min_conf}. Lógica degradada.")

    total = 0
    for reg in registros[:limit] if limit else registros:
        total += 1
        if not reg.codigo:
            logger.row(reg, ResultadoFila.OMITIDO_CODIGO_VACIO, "Código interno vacío", det.captura)
            continue
        if not reg.art_pro:
            logger.row(reg, ResultadoFila.OMITIDO_ARTPRO_VACIO, "Art.Pro. vacío", det.captura)
            continue
        logger.row(
            reg,
            ResultadoFila.SIMULADO_SIN_ACCION,
            f"Simulación dinámica OK. Estado detectado={det.estado}; confianza={det.confianza}",
            det.captura,
        )
    logger.event("FIN_SIMULACION", f"Filas evaluadas de manera segura: {total}")
    return 0


def ejecutar_bloqueado_por_seguridad(cfg: Dict[str, Any], logger: AuditLogger, modo: Modo) -> int:
    det = clasificar_pantalla(cfg, logger)
    msg = (
        f"Modo {modo.value} bloqueado en versión {VERSION}: "
        "las acciones físicas directas requieren homologación de transiciones operativas. "
        f"Estado detectado={det.estado}; confianza={det.confianza}."
    )
    logger.event("BLOQUEO_SEGURIDAD_0001", msg, {"captura": det.captura})
    print("\nBLOQUEO DE SEGURIDAD 0001")
    print(msg)
    return 2


def confirmar_produccion(cfg: Dict[str, Any]) -> None:
    if not cfg.get("production_armed", False):
        raise RuntimeError("Producción no armada: production_armed=false en la configuración.")
    esperado = "EJECUTAR PRODUCCION RPA ART PRO"
    print("ATENCIÓN: modo producción solicitado.")
    print(f"Para continuar escriba exactamente: {esperado}")
    recibido = input("> ").strip()
    if recibido != esperado:
        raise RuntimeError("Confirmación de producción incorrecta. Ejecución cancelada.")


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="RPA Art.Pro. versión 0001 - Anclaje Visual Corregido")
    parser.add_argument("--config", default="rpa_config_0000.json", help="Ruta al JSON de configuración")
    parser.add_argument("--mode", default=None, choices=[m.value for m in Modo], help="Modo de ejecución")
    parser.add_argument("--limit", type=int, default=None, help="Cantidad máxima de filas a evaluar")
    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)
    cfg = cargar_config(Path(args.config))
    modo = validar_modo(args.mode or cfg.get("mode", "simulacion"))
    cfg["mode"] = modo.value

    output_root = resolve_path(cfg.get("output_root", cfg.get("project_root", r"C:\PreciosERP\rpa_art_pro")))
    output_root.mkdir(parents=True, exist_ok=True)
    logger = AuditLogger(output_root)

    try:
        if pyautogui is not None:
            pyautogui.FAILSAFE = bool(cfg.get("failsafe_mouse_corner", True))
            pyautogui.PAUSE = float(cfg.get("timing", {}).get("pyautogui_pause", 0.1)) # Incrementado un poco para dar estabilidad

        registros = preflight(cfg, modo, logger)

        if modo == Modo.SIMULACION:
            return ejecutar_simulacion(cfg, logger, registros, args.limit)

        if modo == Modo.PRODUCCION:
            confirmar_produccion(cfg)

        if not cfg.get("allow_mouse_actions", False):
            return ejecutar_bloqueado_por_seguridad(cfg, logger, modo)

        logger.event("SIN_IMPLEMENTAR", "La versión 0001 no ejecuta transiciones de mouse en entornos reales.")
        return 2

    except Exception as exc:
        logger.event("ERROR_CONTROLADO", str(exc), {"traceback": traceback.format_exc()})
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())