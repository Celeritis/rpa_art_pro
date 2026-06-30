from __future__ import annotations

from pathlib import Path

from .audit import AuditLogger
from .config import build_project_paths, load_config
from .input_csv import read_input_csv
from .interaction_map import load_interaction_map
from .models import ExitCode, Mode
from .perception import BaselinePerceptionAdapter
from .safety import enforce_mode_policy


def run(config_path: Path, mode_text: str | None = None, limit: int | None = None) -> int:
    cfg = load_config(config_path)
    paths = build_project_paths(config_path, cfg)

    requested_mode = Mode(mode_text or cfg["mode"])
    enforce_mode_policy(cfg["enabled_modes"], requested_mode)

    # El mapa se valida en todos los modos; no se ejecuta ninguna acción.
    interactions = load_interaction_map(paths.interaction_map)

    logger = AuditLogger(paths)
    logger.event(
        "INICIO_0002",
        f"Modo={requested_mode.value}; acciones físicas deshabilitadas.",
        {
            "interaction_actions": len(interactions),
            "allow_mouse_actions": cfg["safety"]["allow_mouse_actions"],
            "allow_keyboard_actions": cfg["safety"]["allow_keyboard_actions"],
        },
    )

    if requested_mode == Mode.VALIDATE:
        logger.event("VALIDACION_OK", "Configuración, rutas y mapa de interacción válidos.")
        return int(ExitCode.OK)

    records = read_input_csv(paths.input_csv, cfg["csv"])
    logger.event("CSV_OK", f"Registros leídos: {len(records)}")

    perception = BaselinePerceptionAdapter().inspect()
    logger.event(
        "PERCEPCION_BASELINE",
        perception.detail,
        {"state": perception.state, "confidence": perception.confidence},
    )

    selected = records if limit is None else records[:limit]
    for record in selected:
        if not record.codigo:
            logger.row(record, "OMITIDO_CODIGO_VACIO", "Código interno vacío.")
            continue
        if not record.art_pro:
            logger.row(record, "OMITIDO_ARTPRO_VACIO", "Art.Pro. vacío.")
            continue
        logger.row(
            record,
            "SIMULADO_BASE_0002_SIN_ACCION",
            "Base 0002 validada. Sin percepción GUI ni acción física.",
        )

    logger.event("FIN_SIMULACION_BASE", f"Filas evaluadas: {len(selected)}")
    return int(ExitCode.OK)
