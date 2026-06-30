import json
from pathlib import Path

import pytest

from rpa_0002.config import build_project_paths, load_config
from rpa_0002.models import ConfigError

from .conftest import PROJECT_ROOT


def test_base_config_loads_and_is_safe():
    config_path = PROJECT_ROOT / "rpa_config_0002.json"
    cfg = load_config(config_path)

    assert cfg["version"] == "0002"
    assert cfg["safety"]["allow_mouse_actions"] is False
    assert cfg["safety"]["allow_keyboard_actions"] is False
    assert cfg["safety"]["production_armed"] is False
    assert cfg["enabled_modes"] == ["validate", "simulate"]


def test_project_paths_are_contained_in_project_root():
    config_path = PROJECT_ROOT / "rpa_config_0002.json"
    cfg = load_config(config_path)
    paths = build_project_paths(config_path, cfg)

    for candidate in (
        paths.input_csv,
        paths.logs,
        paths.output,
        paths.evidence,
        paths.assets,
        paths.interaction_map,
    ):
        assert candidate.is_relative_to(paths.root)


def test_config_rejects_path_escape(tmp_path: Path):
    source = json.loads((PROJECT_ROOT / "rpa_config_0002.json").read_text(encoding="utf-8"))
    source["paths"]["logs"] = "../outside"

    config_path = tmp_path / "bad.json"
    config_path.write_text(json.dumps(source), encoding="utf-8")

    cfg = load_config(config_path)
    with pytest.raises(ConfigError, match="intenta salir"):
        build_project_paths(config_path, cfg)
