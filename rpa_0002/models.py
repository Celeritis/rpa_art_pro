from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, IntEnum
from pathlib import Path
from typing import Any


class Mode(str, Enum):
    VALIDATE = "validate"
    SIMULATE = "simulate"
    SEMIAUTOMATICO = "semiautomatico"
    PRODUCCION = "produccion"


class ExitCode(IntEnum):
    OK = 0
    CONFIG_INVALID = 10
    INPUT_INVALID = 11
    POLICY_BLOCKED = 30
    INTERNAL_ERROR = 99


class RpaError(Exception):
    exit_code = ExitCode.INTERNAL_ERROR


class ConfigError(RpaError):
    exit_code = ExitCode.CONFIG_INVALID


class InputError(RpaError):
    exit_code = ExitCode.INPUT_INVALID


class PolicyBlockedError(RpaError):
    exit_code = ExitCode.POLICY_BLOCKED


@dataclass(frozen=True)
class ProjectPaths:
    root: Path
    input_csv: Path
    logs: Path
    output: Path
    evidence: Path
    assets: Path
    interaction_map: Path


@dataclass(frozen=True)
class CsvRecord:
    row_number: int
    codigo: str
    art_pro: str
    descripcion: str = ""


@dataclass(frozen=True)
class InteractionAction:
    action_id: str
    kind: str
    enabled: bool
    source_state: str
    expected_target_state: str
    minimum_confidence: float
    payload: dict[str, Any]
