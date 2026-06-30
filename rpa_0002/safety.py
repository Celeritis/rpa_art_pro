from __future__ import annotations

from .models import Mode, PolicyBlockedError


def enforce_mode_policy(enabled_modes: list[str], requested_mode: Mode) -> None:
    if requested_mode.value not in enabled_modes:
        raise PolicyBlockedError(f"Modo bloqueado por política 0002: {requested_mode.value}")

    if requested_mode in {Mode.SEMIAUTOMATICO, Mode.PRODUCCION}:
        raise PolicyBlockedError(f"Modo bloqueado por política 0002: {requested_mode.value}")


class NoOpActionAdapter:
    """Registra solicitudes de acción sin ejecutar mouse ni teclado."""

    def __init__(self) -> None:
        self.requested_actions: list[str] = []

    def request(self, action_id: str) -> None:
        self.requested_actions.append(action_id)


class BlockedActionAdapter:
    """Representa el bloqueo deliberado de acciones físicas en la versión 0002."""

    def request(self, action_id: str) -> None:
        raise PolicyBlockedError(f"Acción física bloqueada por política 0002: {action_id}")
