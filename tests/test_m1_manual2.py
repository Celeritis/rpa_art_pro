# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent.parent))

from pathlib import Path
from dataclasses import dataclass
from rpa_0002.audit import AuditLogger
from rpa_0002.window_manager import WindowManager


@dataclass
class Paths:
    input_csv: Path = Path("entrada/actualizar-art-pro.csv")
    logs: Path = Path("logs")
    output: Path = Path("salida")
    evidence: Path = Path("evidencias")
    assets: Path = Path("assets")
    interaction_map: Path = Path("interaction_map_0002.json")


def main():
    paths = Paths()
    Path("logs").mkdir(exist_ok=True)
    Path("evidencias").mkdir(exist_ok=True)
    logger = AuditLogger(paths)

    print("Iniciando prueba funcional M1 — WindowManager...")
    wm = WindowManager(config_path=Path("assets/ventana1_00.json"), logger=logger)
    resultado = wm.preparar_ventana()

    print()
    if resultado:
        print("M1 EXITOSO — ventana lista para operar.")
    else:
        print("M1 FALLIDO — revisá los logs.")

    print(f"Log: {logger.jsonl_path}")


if __name__ == "__main__":
    main()