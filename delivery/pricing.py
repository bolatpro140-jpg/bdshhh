"""Тарификация: паттерн Strategy для типов доставки + словари коэффициентов."""

from __future__ import annotations

from abc import ABC
from collections.abc import Callable
from typing import ClassVar

from delivery.models import Order, OrderError

# --- бывшие «магические числа» v1, вынесенные в именованные константы ---
EXPRESS_LONG_DISTANCE_KM = 300
EXPRESS_LONG_DISTANCE_COEF = 1.15
FRAGILE_SURCHARGE = 350
FREIGHT_HEAVY_KG = 500
FREIGHT_HEAVY_COEF = 0.9
DEFAULT_CITY_COEF = 1.25
VIP_DISCOUNT = 500

CITY_COEFFICIENTS: dict[str, float] = {
    "Almaty": 1.0,
    "Astana": 1.1,
    "Shymkent": 0.95,
}


class PricingStrategy(ABC):  # noqa: B024 - базовый класс с готовой реализацией
    """Базовая стратегия: base + weight*per_kg + distance*per_km."""

    base: ClassVar[float]
    per_kg: ClassVar[float]
    per_km: ClassVar[float]

    def calculate(self, order: Order) -> float:
        """Стоимость заказа по тарифу без учёта города и промокода."""
        price = (
            self.base + order.weight_kg * self.per_kg + order.distance_km * self.per_km
        )
        return self.adjust(price, order)

    def adjust(self, price: float, order: Order) -> float:  # noqa: ARG002
        """Хук для надбавок/скидок конкретного типа доставки."""
        return price


class StandardStrategy(PricingStrategy):
    """Обычная доставка."""

    base, per_kg, per_km = 500, 12, 8.5


class ExpressStrategy(PricingStrategy):
    """Экспресс-доставка: надбавка за расстояние."""

    base, per_kg, per_km = 900, 20, 14

    def adjust(self, price: float, order: Order) -> float:
        if order.distance_km > EXPRESS_LONG_DISTANCE_KM:
            return price * EXPRESS_LONG_DISTANCE_COEF
        return price


class FragileStrategy(PricingStrategy):
    """Хрупкие грузы: фиксированная надбавка."""

    base, per_kg, per_km = 700, 15, 10

    def adjust(self, price: float, order: Order) -> float:
        return price + FRAGILE_SURCHARGE


class FreightStrategy(PricingStrategy):
    """Грузовая доставка: скидка на тяжёлые партии."""

    base, per_kg, per_km = 2500, 7, 6

    def adjust(self, price: float, order: Order) -> float:
        if order.weight_kg > FREIGHT_HEAVY_KG:
            return price * FREIGHT_HEAVY_COEF
        return price


STRATEGIES: dict[str, PricingStrategy] = {
    "standard": StandardStrategy(),
    "express": ExpressStrategy(),
    "fragile": FragileStrategy(),
    "freight": FreightStrategy(),
}


def _percent_off(rate: float) -> Callable[[float], float]:
    def apply(price: float) -> float:
        return price - price * rate

    return apply


def _vip(price: float) -> float:
    return max(price - VIP_DISCOUNT, 0)


# Диспетчеризация через словарь вместо цепочки if/elif
PROMOS: dict[str, Callable[[float], float]] = {
    "SALE10": _percent_off(0.1),
    "SALE20": _percent_off(0.2),
    "VIP": _vip,
}


def calculate_price(order: Order) -> float:
    """Итоговая стоимость заказа, округлённая до копеек."""
    strategy = STRATEGIES.get(order.kind)
    if strategy is None:
        raise OrderError(f"неизвестный тип доставки: {order.kind}")
    price = strategy.calculate(order)
    price *= CITY_COEFFICIENTS.get(order.city, DEFAULT_CITY_COEF)
    promo = PROMOS.get(order.promo)
    if promo is not None:
        price = promo(price)
    return round(price, 2)
