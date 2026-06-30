import json
from pathlib import Path

import pytest

from rpa_0002.interaction_map import load_interaction_map
from rpa_0002.models import ConfigError

from .conftest import PROJECT_ROOT


def test_empty_interaction_map_is_valid_for_0002_base():
    actions = load_interaction_map(PROJECT_ROOT / "interaction_map_0002.json")
    assert actions == []


def test_enabled_action_is_rejected(tmp_path: Path):
    payload = {
        "version": "0002",
        "coordinate_space": {"name": "erp_viewport"},
        "targets": {"target_a": {"x": 1, "y": 2}},
        "actions": [
            {
                "id": "unsafe",
                "kind": "mouse",
                "enabled": True,
                "source_state": "S0",
                "expected_target_state": "S1",
                "minimum_confidence": 0.9,
                "target_id": "target_a",
                "button": "left",
                "clicks": 1,
            }
        ],
    }
    path = tmp_path / "unsafe.json"
    path.write_text(json.dumps(payload), encoding="utf-8")

    with pytest.raises(ConfigError, match="enabled=false"):
        load_interaction_map(path)


def test_key_action_requires_single_whitelisted_keypress(tmp_path: Path):
    payload = {
        "version": "0002",
        "coordinate_space": {"name": "erp_viewport"},
        "targets": {},
        "actions": [
            {
                "id": "confirm",
                "kind": "key",
                "enabled": False,
                "source_state": "S3",
                "expected_target_state": "S2",
                "minimum_confidence": 0.9,
                "key": "enter",
                "presses": 2,
            }
        ],
    }
    path = tmp_path / "invalid_key.json"
    path.write_text(json.dumps(payload), encoding="utf-8")

    with pytest.raises(ConfigError, match="exactamente 1"):
        load_interaction_map(path)
