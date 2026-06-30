from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class PerceptionResult:
    state: str
    confidence: float
    detail: str


class BaselinePerceptionAdapter:
    """En 0002 base no captura pantalla ni acciona la interfaz."""

    def inspect(self) -> PerceptionResult:
        return PerceptionResult(
            state="S_BASELINE_PERCEPTION_NOT_IMPLEMENTED",
            confidence=0.0,
            detail="La percepción GUI se incorpora después de validar la base 0002.",
        )
