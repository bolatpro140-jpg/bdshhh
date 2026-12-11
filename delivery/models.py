"""Модели данных сервиса доставки."""

from __future__ import annotations

from dataclasses import dataclass, field


class OrderError(ValueError):
    """Заказ не прошёл разбор или валидацию."""


@dataclass(frozen=True, slots=True)
class Order:
    """Заказ на доставку."""

    order_id: str
    weight_kg: float
    distance_km: float
    kind: str
    city: str
    promo: str = ""


@dataclass(frozen=True, slots=True)
class PricedOrder:
    """Заказ с рассчитанной стоимостью."""

    order_id: str
    price: float


@dataclass(slots=True)
class BatchResult:
    """Результат пакетной обработки: успешные заказы и ошибки."""

    priced: list[PricedOrder] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    @property
    def total(self) -> float:
        """Сумма стоимостей всех успешно обработанных заказов."""
        return sum(item.price for item in self.priced)
