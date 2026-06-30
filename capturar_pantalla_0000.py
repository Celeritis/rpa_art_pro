# -*- coding: utf-8 -*-
"""
capturar_pantalla_0000.py
Captura pantalla de la ventana x2Go si está visible; si no, captura pantalla completa.
Guarda PNG en evidencias/ y OCR opcional en TXT.
"""
from __future__ import annotations
import argparse
import datetime as dt
import json
import os
from pathlib import Path

try:
    import pyautogui
except Exception as exc:
    raise SystemExit("ERROR: falta pyautogui. Instalar dependencias con instalar_dependencias_0000.bat") from exc

try:
    import pygetwindow as gw
except Exception:
    gw = None

try:
    from PIL import Image
except Exception:
    Image = None

try:
    import pytesseract
except Exception:
    pytesseract = None


def cargar_config(path: Path):
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def buscar_ventana(title_contains: str):
    if gw is None:
        return None
    wins = [w for w in gw.getAllWindows() if title_contains.lower() in (w.title or "").lower() and w.width > 200 and w.height > 200]
    return wins[0] if wins else None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="rpa_config_0000.json")
    parser.add_argument("--prefijo", default="manual")
    parser.add_argument("--ocr", action="store_true", help="Además intenta OCR y guarda .txt")
    args = parser.parse_args()

    cfg = cargar_config(Path(args.config))
    evidence_dir = Path(os.path.expandvars(cfg.get("folders", {}).get("evidencias", r"C:\PreciosERP\rpa_art_pro\evidencias")))
    evidence_dir.mkdir(parents=True, exist_ok=True)
    title_contains = cfg.get("window", {}).get("title_contains", "X2GO")

    win = buscar_ventana(title_contains)
    region = None
    if win:
        try:
            win.activate()
        except Exception:
            pass
        region = (win.left, win.top, win.width, win.height)
        print(f"Ventana detectada: {win.title} | region={region}")
    else:
        print("No se detectó x2Go; se capturará pantalla completa.")

    stamp = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    out = evidence_dir / f"{args.prefijo}_0000_{stamp}.png"
    img = pyautogui.screenshot(region=region)
    img.save(out)
    print(f"Captura guardada: {out}")

    if args.ocr:
        if pytesseract is None or Image is None:
            print("OCR no disponible: falta pytesseract/Pillow.")
            return
        tcmd = cfg.get("ocr", {}).get("tesseract_cmd")
        if tcmd and Path(tcmd).exists():
            pytesseract.pytesseract.tesseract_cmd = tcmd
        texto = pytesseract.image_to_string(Image.open(out), lang=cfg.get("ocr", {}).get("lang", "eng"), config=f"--psm {cfg.get('ocr', {}).get('psm_block', 6)}")
        txt = out.with_suffix(".ocr.txt")
        txt.write_text(texto, encoding="utf-8")
        print(f"OCR guardado: {txt}")


if __name__ == "__main__":
    main()
