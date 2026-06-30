import json
from pathlib import Path

from rpa_0002.runner import run


def _write_base_files(root: Path, csv_text: str) -> Path:
    (root / "entrada").mkdir()
    (root / "logs").mkdir()
    (root / "salida").mkdir()
    (root / "evidencias").mkdir()
    (root / "assets").mkdir()

    config = {
        "version": "0002",
        "project_root": ".",
        "mode": "simulate",
        "enabled_modes": ["validate", "simulate"],
        "csv": {
            "path": "entrada/actualizar-art-pro.csv",
            "delimiter": ";",
            "encoding": "utf-8-sig",
            "columns": {"codigo": "Codigo", "art_pro": "Art.Pro.", "descripcion": "Descripcion"},
        },
        "paths": {
            "logs": "logs",
            "output": "salida",
            "evidence": "evidencias",
            "assets": "assets",
        },
        "interaction_map": "interaction_map_0002.json",
        "safety": {
            "allow_mouse_actions": False,
            "allow_keyboard_actions": False,
            "production_armed": False,
            "minimum_state_confidence": 0.9,
        },
    }
    config_path = root / "rpa_config_0002.json"
    config_path.write_text(json.dumps(config), encoding="utf-8")
    (root / "interaction_map_0002.json").write_text(
        json.dumps(
            {
                "version": "0002",
                "coordinate_space": {"name": "erp_viewport"},
                "targets": {},
                "actions": [],
            }
        ),
        encoding="utf-8",
    )
    (root / "entrada" / "actualizar-art-pro.csv").write_text(csv_text, encoding="utf-8-sig")
    return config_path


def test_validate_does_not_require_input_csv_or_gui(tmp_path: Path):
    config_path = _write_base_files(tmp_path, "Codigo;Art.Pro.\n")
    (tmp_path / "entrada" / "actualizar-art-pro.csv").unlink()

    assert run(config_path, mode_text="validate") == 0
    assert list((tmp_path / "logs").glob("0002_*/events.jsonl"))


def test_simulate_reads_csv_and_creates_auditable_results_without_actions(tmp_path: Path):
    config_path = _write_base_files(
        tmp_path,
        "Codigo;Art.Pro.;Descripcion\n100;ABC;Prueba\n;DEF;Sin codigo\n",
    )

    assert run(config_path, mode_text="simulate") == 0

    output_files = list((tmp_path / "salida").glob("0002_*/resultado.csv"))
    assert len(output_files) == 1

    content = output_files[0].read_text(encoding="utf-8-sig")
    assert "SIMULADO_BASE_0002_SIN_ACCION" in content
    assert "OMITIDO_CODIGO_VACIO" in content
    assert "pyautogui" not in content.lower()
