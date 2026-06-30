# -*- coding: utf-8 -*-
"""Entry point de la base segura 0002 del agente RPA Art.Pro."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from rpa_0002.models import ExitCode, Mode, RpaError
from rpa_0002.runner import run


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="RPA Art.Pro. 0002 - base segura sin acciones físicas"
    )
    parser.add_argument(
        "--config",
        default="rpa_config_0002.json",
        help="Ruta al JSON de configuración 0002.",
    )
    parser.add_argument(
        "--mode",
        choices=[mode.value for mode in Mode],
        default=None,
        help="Modo de ejecución. 0002 sólo permite validate y simulate.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Máximo de filas a evaluar en simulate.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    try:
        return run(
            config_path=Path(args.config).resolve(),
            mode_text=args.mode,
            limit=args.limit,
        )
    except RpaError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return int(exc.exit_code)
    except Exception as exc:  # pragma: no cover - última barrera de CLI
        print(f"ERROR INTERNO: {exc}", file=sys.stderr)
        return int(ExitCode.INTERNAL_ERROR)


if __name__ == "__main__":
    raise SystemExit(main())
