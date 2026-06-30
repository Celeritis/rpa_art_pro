from __future__ import annotations

import csv
from pathlib import Path

from .models import CsvRecord, InputError


def _normalize(value: object) -> str:
    return "" if value is None else str(value).strip()


def read_input_csv(path: Path, csv_cfg: dict) -> list[CsvRecord]:
    if not path.exists():
        raise InputError(f"No existe el CSV de entrada: {path}")

    delimiter = csv_cfg["delimiter"]
    encoding = csv_cfg["encoding"]
    columns = csv_cfg["columns"]

    try:
        with path.open("r", encoding=encoding, newline="") as handle:
            reader = csv.DictReader(handle, delimiter=delimiter)
            fieldnames = reader.fieldnames or []

            required_headers = [columns["codigo"], columns["art_pro"]]
            missing = [header for header in required_headers if header not in fieldnames]
            if missing:
                raise InputError(
                    "El CSV no contiene columnas requeridas: "
                    + ", ".join(missing)
                    + ". Columnas leídas: "
                    + ", ".join(fieldnames)
                )

            records: list[CsvRecord] = []
            for row_number, row in enumerate(reader, start=2):
                records.append(
                    CsvRecord(
                        row_number=row_number,
                        codigo=_normalize(row.get(columns["codigo"])),
                        art_pro=_normalize(row.get(columns["art_pro"])),
                        descripcion=_normalize(row.get(columns.get("descripcion", ""))),
                    )
                )
            return records
    except UnicodeDecodeError as exc:
        raise InputError(f"No se pudo leer el CSV con encoding={encoding}: {exc}") from exc
