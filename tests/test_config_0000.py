import json
from pathlib import Path


def test_config_version_and_paths():
    cfg = json.loads(Path("rpa_config_0000.json").read_text(encoding="utf-8"))
    assert cfg["version"] == "0000"
    assert cfg["project_root"].endswith(r"rpa_art_pro")
    assert cfg["input_csv"].endswith(r"entrada\actualizar-art-pro.csv")
    assert cfg["allow_mouse_actions"] is False
    assert cfg["production_armed"] is False
