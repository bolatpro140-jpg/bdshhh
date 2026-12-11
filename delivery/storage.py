"""Слой хранения: чтение CSV и запись JSON-отчёта."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from delivery.models import BatchResult


def read_rows(path: Path) -> list[list[str]]:
    """Читает все строки CSV-файла."""
    with path.open(newline="", encoding="utf-8") as file:
        return list(csv.reader(file))


def write_report(path: Path, result: BatchResult) -> None:
    """Записывает JSON-отчёт с итогом, заказами и ошибками."""
    payload = {
        "total": result.total,
        "orders": [
            {"id": item.order_id, "price": item.price} for item in result.priced
        ],
        "errors": result.errors,
    }
    with path.open("w", encoding="utf-8") as file:
        json.dump(payload, file, ensure_ascii=False, indent=2)
