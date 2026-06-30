from __future__ import annotations

import csv
import datetime as dt
import json
import secrets
from pathlib import Path
from typing import Any

from .models import CsvRecord, ProjectPaths


class AuditLogger:
    def __init__(self, paths: ProjectPaths) -> None:
        stamp = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
        self.run_id = f"0002_{stamp}_{secrets.token_hex(4).upper()}"

        self.log_dir = paths.logs / self.run_id
        self.output_dir = paths.output / self.run_id
        self.evidence_dir = paths.evidence / self.run_id

        for directory in (self.log_dir, self.output_dir, self.evidence_dir):
            directory.mkdir(parents=True, exist_ok=True)

        self.events_path = self.log_dir / "events.jsonl"
        self.results_path = self.output_dir / "resultado.csv"

        with self.results_path.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.writer(handle, delimiter=";")
            writer.writerow(
                [
                    "fecha_hora",
                    "run_id",
                    "version",
                    "fila_csv",
                    "codigo",
                    "art_pro",
                    "resultado",
                    "detalle",
                ]
            )

    @staticmethod
    def _now() -> str:
        return dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def event(self, event_name: str, detail: str, extra: dict[str, Any] | None = None) -> None:
        payload: dict[str, Any] = {
            "fecha_hora": self._now(),
            "run_id": self.run_id,
            "version": "0002",
            "evento": event_name,
            "detalle": detail,
        }
        if extra:
            payload.update(extra)

        with self.events_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(payload, ensure_ascii=False) + "\n")

        print(f"[{payload['fecha_hora']}] {event_name}: {detail}")

    def row(self, record: CsvRecord, result: str, detail: str) -> None:
        with self.results_path.open("a", encoding="utf-8-sig", newline="") as handle:
            writer = csv.writer(handle, delimiter=";")
            writer.writerow(
                [
                    self._now(),
                    self.run_id,
                    "0002",
                    record.row_number,
                    record.codigo,
                    record.art_pro,
                    result,
                    detail,
                ]
            )
