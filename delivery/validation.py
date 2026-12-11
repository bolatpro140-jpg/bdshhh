"""Разбор и валидация строк CSV."""

from __future__ import annotations

import math
from collections.abc import Sequence

from delivery.models import Order, OrderError

EXPECTED_COLUMNS = 6
MAX_WEIGHT_KG = 1000
MAX_DISTANCE_KM = 5000


def _parse_positive(raw: str, name: str, upper: float) -> float:
    try:
        value = float(raw)
    except ValueError as exc:
        raise OrderError(f"{name}: не число ({raw!r})") from exc
    if not math.isfinite(value) or not 0 < value <= upper:
        raise OrderError(f"{name}: значение {raw} вне диапазона (0, {upper}]")
    return value


def validate_numbers(weight_kg: float, distance_km: float) -> None:
    """Проверяет уже разобранные числа (используется командой quote)."""
    _parse_positive(str(weight_kg), "вес", MAX_WEIGHT_KG)
    _parse_positive(str(distance_km), "расстояние", MAX_DISTANCE_KM)


def parse_row(row: Sequence[str]) -> Order:
    """Преобразует строку CSV в Order или бросает OrderError."""
    if len(row) < EXPECTED_COLUMNS:
        raise OrderError(f"неполная строка: {list(row)}")
    order_id, weight, distance, kind, city, promo = row[:EXPECTED_COLUMNS]
    return Order(
        order_id=order_id,
        weight_kg=_parse_positive(weight, "вес", MAX_WEIGHT_KG),
        distance_km=_parse_positive(distance, "расстояние", MAX_DISTANCE_KM),
        kind=kind,
        city=city,
        promo=promo,
    )
