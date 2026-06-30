# -*- coding: utf-8 -*-
"""
calibrar_coordenadas_0000.py
Calibrador simple para registrar coordenadas absolutas y relativas a la ventana x2Go.

Uso:
  py calibrar_coordenadas_0000.py --config rpa_config_0000.json

No ejecuta acciones sobre el ERP. Solo mide y registra.
"""
from __future__ import annotations
import argparse
import csv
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
    args = parser.parse_args()

    cfg = cargar_config(Path(args.config))
    title_contains = cfg.get("window", {}).get("title_contains", "X2GO")
    log_dir = Path(os.path.expandvars(cfg.get("folders", {}).get("logs", r"C:\PreciosERP\rpa_art_pro\logs")))
    log_dir.mkdir(parents=True, exist_ok=True)
    out = log_dir / f"calibracion_0000_{dt.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

    print("Calibrador RPA Art.Pro. 0000")
    print("Deje el mouse sobre el punto a medir y presione ENTER.")
    print("Escriba q + ENTER para salir.\n")
    print(f"Archivo de registro: {out}\n")

    with out.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow(["fecha_hora", "abs_x", "abs_y", "rel_x2go_x", "rel_x2go_y", "window_left", "window_top", "window_width", "window_height", "window_title", "nota"])
        while True:
            nota = input("Medir> ").strip()
            if nota.lower() == "q":
                break
            x, y = pyautogui.position()
            win = buscar_ventana(title_contains)
            if win:
                rx, ry = x - win.left, y - win.top
                print(f"ABS: [{x}, {y}] | REL_X2GO: [{rx}, {ry}] | ventana: left={win.left}, top={win.top}, w={win.width}, h={win.height}")
                writer.writerow([dt.datetime.now().isoformat(sep=' ', timespec='seconds'), x, y, rx, ry, win.left, win.top, win.width, win.height, win.title, nota])
            else:
                print(f"ABS: [{x}, {y}] | No se detectó ventana con título que contenga {title_contains!r}")
                writer.writerow([dt.datetime.now().isoformat(sep=' ', timespec='seconds'), x, y, "", "", "", "", "", "", "", nota])
            f.flush()


if __name__ == "__main__":
    main()
