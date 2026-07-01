"""Prueba funcional manual de WindowManager (M1).

Ejecutar desde la raíz del proyecto en Windows:
    python tests/test_m1_manual.py

Requiere las dependencias de escritorio instaladas:
    pip install pyautogui pygetwindow pytesseract pillow

El ERP X2Go debe estar corriendo en la sesión de Windows antes de ejecutar.
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

# Permite resolver el paquete rpa_0002 desde cualquier CWD dentro del proyecto.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from rpa_0002.audit import AuditLogger
from rpa_0002.models import ProjectPaths
from rpa_0002.window_manager import WindowManager


def _construir_paths_prueba(tmp_dir: Path) -> ProjectPaths:
    """Construye un ProjectPaths mínimo con directorios temporales.

    Los directorios de logs, output y evidence se crean dentro de *tmp_dir*
    para que AuditLogger pueda escribir sin tocar el árbol del proyecto.
    Los campos root, input_csv, assets e interaction_map apuntan al proyecto
    real (solo lectura durante esta prueba).
    """
    raiz = Path(__file__).resolve().parent.parent

    logs_dir = tmp_dir / "logs"
    output_dir = tmp_dir / "output"
    evidence_dir = tmp_dir / "evidence"
    for d in (logs_dir, output_dir, evidence_dir):
        d.mkdir(parents=True, exist_ok=True)

    return ProjectPaths(
        root=raiz,
        input_csv=raiz / "input" / "dummy.csv",   # no se lee en esta prueba
        logs=logs_dir,
        output=output_dir,
        evidence=evidence_dir,
        assets=raiz / "assets",
        interaction_map=raiz / "interaction_map_0002.json",
    )


def main() -> None:
    config_path = Path("assets/ventana1_00.json")

    if not config_path.exists():
        print(f"[ERROR] No se encontró el archivo de configuración: {config_path}")
        print("        Asegurate de ejecutar el script desde la raíz del proyecto.")
        sys.exit(1)

    with tempfile.TemporaryDirectory(prefix="rpa_m1_prueba_") as tmp_str:
        tmp_dir = Path(tmp_str)
        paths = _construir_paths_prueba(tmp_dir)
        logger = AuditLogger(paths)

        print(f"\n{'='*60}")
        print(f"  run_id  : {logger.run_id}")
        print(f"  config  : {config_path.resolve()}")
        print(f"  logs    : {logger.events_path}")
        print(f"{'='*60}\n")

        manager = WindowManager(config_path=config_path, logger=logger)

        print("Iniciando WindowManager.preparar_ventana() ...\n")
        resultado: bool = manager.preparar_ventana()

        print(f"\n{'='*60}")
        if resultado:
            print("  RESULTADO: OK — ventana lista para operar.")
        else:
            print("  RESULTADO: FALLO — alguna fase crítica no se completó.")
        print(f"{'='*60}")
        print(f"\nEventos registrados en: {logger.events_path}\n")

        sys.exit(0 if resultado else 1)


if __name__ == "__main__":
    main()
