import pytest

from delivery.models import Order, OrderError
from delivery.pricing import PROMOS, calculate_price


def make_order(**overrides: object) -> Order:
    data: dict[str, object] = {
        "order_id": "t",
        "weight_kg": 10,
        "distance_km": 100,
        "kind": "standard",
        "city": "Almaty",
        "promo": "",
    }
    data.update(overrides)
    return Order(**data)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("kind", "weight", "distance", "expected"),
    [
        ("standard", 10, 100, 1470.0),  # 500 + 120 + 850
        ("express", 10, 100, 2500.0),  # 900 + 200 + 1400
        ("fragile", 10, 100, 2200.0),  # 700 + 150 + 1000 + 350
        ("freight", 10, 100, 3170.0),  # 2500 + 70 + 600
    ],
)
def test_each_strategy_base_price(kind, weight, distance, expected):
    order = make_order(kind=kind, weight_kg=weight, distance_km=distance)
    assert calculate_price(order) == expected


@pytest.mark.parametrize("distance", [300, 301])  # граница: > 300 км даёт 1.15
def test_express_long_distance_boundary(distance):
    order = make_order(kind="express", weight_kg=0.5, distance_km=distance)
    base = 900 + 0.5 * 20 + distance * 14
    expected_price = round(base * (1.15 if distance > 300 else 1), 2)
    assert calculate_price(order) == expected_price


@pytest.mark.parametrize(("weight", "discounted"), [(500, False), (501, True)])
def test_freight_heavy_discount_boundary(weight, discounted):
    order = make_order(kind="freight", weight_kg=weight, distance_km=10)
    base = 2500 + weight * 7 + 10 * 6
    assert calculate_price(order) == round(base * (0.9 if discounted else 1), 2)


@pytest.mark.parametrize(
    ("city", "coef"),
    [("Almaty", 1.0), ("Astana", 1.1), ("Shymkent", 0.95), ("Karaganda", 1.25)],
)
def test_city_coefficients(city, coef):
    assert calculate_price(make_order(city=city)) == round(1470 * coef, 2)


def test_promos_are_applied():
    assert calculate_price(make_order(promo="SALE10")) == 1323.0
    assert calculate_price(make_order(promo="SALE20")) == 1176.0
    assert calculate_price(make_order(promo="VIP")) == 970.0


def test_vip_promo_never_goes_below_zero():
    order = make_order(weight_kg=1, distance_km=1, promo="VIP")
    assert calculate_price(order) == 20.5
    assert PROMOS["VIP"](100) == 0


def test_unknown_promo_is_ignored():
    assert calculate_price(make_order(promo="NOPE")) == 1470.0


def test_unknown_kind_raises():
    with pytest.raises(OrderError, match="неизвестный тип"):
        calculate_price(make_order(kind="teleport"))
