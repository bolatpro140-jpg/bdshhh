"""Сервисный слой: бизнес-логика без ввода/вывода."""

from __future__ import annotations

from collections.abc import Iterable, Sequence

from delivery.models import BatchResult, Order, OrderError, PricedOrder
from delivery.pricing import calculate_price
from delivery.validation import parse_row

HEADER_MARKER = "id"


class DeliveryService:
    """Обрабатывает заказы; не знает ни про файлы, ни про print()."""

    def quote(self, order: Order) -> float:
        """Стоимость одного заказа."""
        return calculate_price(order)

    def process(self, rows: Iterable[Sequence[str]]) -> BatchResult:
        """Обрабатывает строки CSV, собирая результаты и ошибки."""
        result = BatchResult()
        for row in rows:
            if not row or row[0] == HEADER_MARKER:
                continue
            try:
                order = parse_row(row)
                price = self.quote(order)
            except OrderError as exc:
                result.errors.append(f"{list(row)[:1]}: {exc}")
                continue
            result.priced.append(PricedOrder(order.order_id, price))
        return result
