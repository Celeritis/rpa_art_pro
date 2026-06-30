from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .models import ConfigError, InteractionAction

_ALLOWED_KEYS = {"enter", "escape", "tab"}
_ALLOWED_BUTTONS = {"left", "right", "middle"}


def load_interaction_map(path: Path) -> list[InteractionAction]:
    if not path.exists():
        raise ConfigError(f"No existe interaction_map: {path}")

    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ConfigError(f"interaction_map JSON inválido: {exc}") from exc

    if not isinstance(raw, dict):
        raise ConfigError("interaction_map debe ser un objeto JSON.")

    if raw.get("version") != "0002":
        raise ConfigError("interaction_map.version debe ser '0002'.")

    coordinate_space = raw.get("coordinate_space")
    if not isinstance(coordinate_space, dict):
        raise ConfigError("interaction_map.coordinate_space debe ser un objeto.")

    if coordinate_space.get("name") != "erp_viewport":
        raise ConfigError("interaction_map sólo admite coordinate_space.name='erp_viewport'.")

    targets = raw.get("targets", {})
    if not isinstance(targets, dict):
        raise ConfigError("interaction_map.targets debe ser un objeto.")

    for target_id, target in targets.items():
        if not isinstance(target_id, str) or not target_id.strip():
            raise ConfigError("Cada target debe tener identificador no vacío.")
        if not isinstance(target, dict):
            raise ConfigError(f"Target inválido: {target_id}")
        x, y = target.get("x"), target.get("y")
        if not isinstance(x, int) or isinstance(x, bool) or x < 0:
            raise ConfigError(f"Target {target_id}.x debe ser entero >= 0.")
        if not isinstance(y, int) or isinstance(y, bool) or y < 0:
            raise ConfigError(f"Target {target_id}.y debe ser entero >= 0.")

    actions_raw = raw.get("actions", [])
    if not isinstance(actions_raw, list):
        raise ConfigError("interaction_map.actions debe ser una lista.")

    actions: list[InteractionAction] = []
    ids: set[str] = set()

    for action in actions_raw:
        if not isinstance(action, dict):
            raise ConfigError("Cada acción debe ser un objeto JSON.")

        action_id = action.get("id")
        if not isinstance(action_id, str) or not action_id.strip():
            raise ConfigError("Cada acción requiere id no vacío.")
        if action_id in ids:
            raise ConfigError(f"ID de acción duplicado: {action_id}")
        ids.add(action_id)

        if action.get("enabled") is not False:
            raise ConfigError("0002 exige enabled=false para todas las acciones.")

        kind = action.get("kind")
        if kind not in {"mouse", "key"}:
            raise ConfigError(f"Acción {action_id}: kind debe ser mouse o key.")

        source = action.get("source_state")
        target_state = action.get("expected_target_state")
        if not isinstance(source, str) or not source.strip():
            raise ConfigError(f"Acción {action_id}: source_state requerido.")
        if not isinstance(target_state, str) or not target_state.strip():
            raise ConfigError(f"Acción {action_id}: expected_target_state requerido.")

        confidence = action.get("minimum_confidence")
        if not isinstance(confidence, (int, float)) or isinstance(confidence, bool):
            raise ConfigError(f"Acción {action_id}: minimum_confidence inválido.")
        if not 0.0 <= float(confidence) <= 1.0:
            raise ConfigError(f"Acción {action_id}: minimum_confidence fuera de rango.")

        if kind == "mouse":
            target_id = action.get("target_id")
            if target_id not in targets:
                raise ConfigError(f"Acción {action_id}: target_id inexistente.")
            if action.get("button") not in _ALLOWED_BUTTONS:
                raise ConfigError(f"Acción {action_id}: button inválido.")
            clicks = action.get("clicks")
            if not isinstance(clicks, int) or isinstance(clicks, bool) or clicks < 1:
                raise ConfigError(f"Acción {action_id}: clicks debe ser entero >= 1.")
        else:
            if action.get("key") not in _ALLOWED_KEYS:
                raise ConfigError(f"Acción {action_id}: key no permitida.")
            presses = action.get("presses")
            if not isinstance(presses, int) or isinstance(presses, bool) or presses != 1:
                raise ConfigError(f"Acción {action_id}: presses debe ser exactamente 1 en 0002.")

        actions.append(
            InteractionAction(
                action_id=action_id,
                kind=kind,
                enabled=False,
                source_state=source,
                expected_target_state=target_state,
                minimum_confidence=float(confidence),
                payload=action,
            )
        )

    return actions
