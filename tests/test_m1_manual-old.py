# -*- coding: utf-8 -*-
"""
test_m1_manual.py
Prueba funcional manual del módulo M1 WindowManager.
Ejecutar con el cliente X2Go abierto y el ERP visible en el escritorio.
"""
import sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent.parent))

from pathlib import Path
from rpa_0002.config import load_config
from rpa_0002.audit import AuditLogger
from rpa_0002.paths import build_project_paths
from rpa_0002.window_manager import WindowManager


def main():
    config_path = Path("rpa_config_0002.json")
    cfg = load_config(config_path)
    paths = build_project_paths(config_path, cfg)
    logger = AuditLogger(paths)

    print("Iniciando prueba funcional M1 — WindowManager...")
    wm = WindowManager(config_path=Path("assets/ventana1_00.json"), logger=logger)
    resultado = wm.preparar_ventana()

    print()
    if resultado:
        print("✅ M1 EXITOSO — ventana X2Go y ERP detectados y maximizados.")
    else:
        print("❌ M1 FALLIDO — revisá los logs en la carpeta logs/")

    print(f"Log de eventos: {logger.jsonl_path}")


if __name__ == "__main__":
    main()