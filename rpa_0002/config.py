from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .models import ConfigError, Mode, ProjectPaths
from .paths import project_root_from_config, resolve_inside_root


_REQUIRED_TOP_LEVEL = {
    "version",
    "project_root",
    "mode",
    "enabled_modes",
    "csv",
    "paths",
    "interaction_map",
    "safety",
}


def _require_mapping(value: Any, field_name: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ConfigError(f"{field_name} debe ser un objeto JSON.")
    return value


def _require_string(value: Any, field_name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ConfigError(f"{field_name} debe ser una cadena no vacía.")
    return value.strip()


def _validate_confidence(value: Any, field_name: str) -> float:
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        raise ConfigError(f"{field_name} debe ser numérico.")
    value = float(value)
    if not 0.0 <= value <= 1.0:
        raise ConfigError(f"{field_name} debe estar entre 0.0 y 1.0.")
    return value


def load_config(config_path: Path) -> dict[str, Any]:
    if not config_path.exists():
        raise ConfigError(f"No existe el archivo de configuración: {config_path}")

    try:
        raw = json.loads(config_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ConfigError(f"JSON inválido en configuración: {exc}") from exc

    cfg = _require_mapping(raw, "configuración")
    missing = sorted(_REQUIRED_TOP_LEVEL - set(cfg))
    if missing:
        raise ConfigError(f"Faltan claves obligatorias en configuración: {missing}")

    if cfg.get("version") != "0002":
        raise ConfigError("version debe ser exactamente '0002'.")

    mode_text = _require_string(cfg["mode"], "mode")
    try:
        Mode(mode_text)
    except ValueError as exc:
        raise ConfigError("mode no es válido.") from exc

    enabled_modes = cfg["enabled_modes"]
    if not isinstance(enabled_modes, list) or not enabled_modes:
        raise ConfigError("enabled_modes debe ser una lista no vacía.")

    unsupported = set(enabled_modes) - {Mode.VALIDATE.value, Mode.SIMULATE.value}
    if unsupported:
        raise ConfigError(
            "0002 sólo permite validate y simulate; modos no permitidos: "
            + ", ".join(sorted(unsupported))
        )

    csv_cfg = _require_mapping(cfg["csv"], "csv")
    _require_string(csv_cfg.get("path"), "csv.path")
    _require_string(csv_cfg.get("delimiter"), "csv.delimiter")
    _require_string(csv_cfg.get("encoding"), "csv.encoding")
    columns = _require_mapping(csv_cfg.get("columns"), "csv.columns")
    for logical_name in ("codigo", "art_pro"):
        _require_string(columns.get(logical_name), f"csv.columns.{logical_name}")
    if "descripcion" in columns:
        _require_string(columns["descripcion"], "csv.columns.descripcion")

    paths_cfg = _require_mapping(cfg["paths"], "paths")
    for field in ("logs", "output", "evidence", "assets"):
        _require_string(paths_cfg.get(field), f"paths.{field}")

    _require_string(cfg["interaction_map"], "interaction_map")

    safety = _require_mapping(cfg["safety"], "safety")
    if safety.get("allow_mouse_actions") is not False:
        raise ConfigError("0002 exige safety.allow_mouse_actions=false.")
    if safety.get("allow_keyboard_actions") is not False:
        raise ConfigError("0002 exige safety.allow_keyboard_actions=false.")
    if safety.get("production_armed") is not False:
        raise ConfigError("0002 exige safety.production_armed=false.")
    _validate_confidence(safety.get("minimum_state_confidence"), "safety.minimum_state_confidence")

    return cfg


def build_project_paths(config_path: Path, cfg: dict[str, Any]) -> ProjectPaths:
    root = project_root_from_config(config_path, cfg["project_root"])

    paths_cfg = cfg["paths"]
    return ProjectPaths(
        root=root,
        input_csv=resolve_inside_root(root, cfg["csv"]["path"], "csv.path"),
        logs=resolve_inside_root(root, paths_cfg["logs"], "paths.logs"),
        output=resolve_inside_root(root, paths_cfg["output"], "paths.output"),
        evidence=resolve_inside_root(root, paths_cfg["evidence"], "paths.evidence"),
        assets=resolve_inside_root(root, paths_cfg["assets"], "paths.assets"),
        interaction_map=resolve_inside_root(root, cfg["interaction_map"], "interaction_map"),
    )
