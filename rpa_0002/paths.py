from __future__ import annotations

from pathlib import Path, PureWindowsPath

from .models import ConfigError


def project_root_from_config(config_path: Path, configured_root: str) -> Path:
    if not isinstance(configured_root, str) or not configured_root.strip():
        raise ConfigError("project_root debe ser una ruta relativa no vacía.")

    raw = configured_root.strip()
    windows_path = PureWindowsPath(raw)

    if Path(raw).is_absolute() or windows_path.is_absolute() or raw.startswith("\\\\"):
        raise ConfigError("project_root debe ser relativo al directorio del archivo de configuración.")

    root = (config_path.parent / raw).resolve()
    return root


def resolve_inside_root(root: Path, relative_path: str, field_name: str) -> Path:
    if not isinstance(relative_path, str) or not relative_path.strip():
        raise ConfigError(f"{field_name} debe ser una ruta relativa no vacía.")

    raw = relative_path.strip()
    windows_path = PureWindowsPath(raw)

    if Path(raw).is_absolute() or windows_path.is_absolute() or raw.startswith("\\\\"):
        raise ConfigError(f"{field_name} debe ser relativo a project_root.")

    candidate = (root / raw).resolve()

    try:
        candidate.relative_to(root)
    except ValueError as exc:
        raise ConfigError(f"{field_name} intenta salir de project_root: {relative_path}") from exc

    return candidate
