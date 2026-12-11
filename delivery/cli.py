"""Точка входа: единственное место, где есть print() и разбор аргументов."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from delivery.models import Order, OrderError
from delivery.service import DeliveryService
from delivery.storage import read_rows, write_report
from delivery.validation import MAX_DISTANCE_KM, MAX_WEIGHT_KG, validate_numbers


def build_parser() -> argparse.ArgumentParser:
    """Собирает разбор аргументов командной строки."""
    parser = argparse.ArgumentParser(prog="delivery")
    sub = parser.add_subparsers(dest="command", required=True)

    batch = sub.add_parser("batch", help="обработать CSV с заказами")
    batch.add_argument("csv_path", type=Path)
    batch.add_argument("--report", type=Path, default=Path("report.json"))

    quote = sub.add_parser("quote", help="быстрая оценка одного заказа")
    quote.add_argument(
        "--weight", type=float, required=True, help=f"кг, до {MAX_WEIGHT_KG}"
    )
    quote.add_argument(
        "--distance", type=float, required=True, help=f"км, до {MAX_DISTANCE_KM}"
    )
    quote.add_argument("--kind", required=True)
    quote.add_argument("--city", required=True)
    quote.add_argument("--promo", default="")
    return parser


def _run_batch(args: argparse.Namespace) -> int:
    try:
        rows = read_rows(args.csv_path)
    except OSError as exc:
        print(f"Не удалось прочитать файл: {exc}", file=sys.stderr)
        return 1
    result = DeliveryService().process(rows)
    for item in result.priced:
        print(f"order {item.order_id}: {item.price}")
    for error in result.errors:
        print(f"error {error}", file=sys.stderr)
    print(f"TOTAL: {result.total}")
    write_report(args.report, result)
    return 0


def _run_quote(args: argparse.Namespace) -> int:
    try:
        validate_numbers(args.weight, args.distance)
        order = Order(
            "quote", args.weight, args.distance, args.kind, args.city, args.promo
        )
        price = DeliveryService().quote(order)
    except OrderError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"price: {price}")
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    """Точка входа; возвращает код завершения процесса."""
    args = build_parser().parse_args(argv)
    if args.command == "batch":
        return _run_batch(args)
    return _run_quote(args)
