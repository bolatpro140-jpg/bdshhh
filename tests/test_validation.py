import pytest

from delivery.models import OrderError
from delivery.validation import parse_row, validate_numbers

GOOD = ["1", "10", "100", "standard", "Almaty", ""]


def test_parse_valid_row():
    order = parse_row(GOOD)
    assert (order.order_id, order.weight_kg, order.distance_km) == ("1", 10.0, 100.0)
    assert order.kind == "standard"


@pytest.mark.parametrize(("weight", "distance"), [("1000", "5000"), ("0.01", "0.01")])
def test_boundary_values_are_accepted(weight, distance):
    parse_row(["1", weight, distance, "standard", "Almaty", ""])


@pytest.mark.parametrize(
    ("weight", "distance"),
    [("0", "10"), ("-5", "10"), ("1000.01", "10"), ("10", "0"), ("10", "5001")],
)
def test_out_of_range_values_rejected(weight, distance):
    with pytest.raises(OrderError, match="вне диапазона"):
        parse_row(["1", weight, distance, "standard", "Almaty", ""])


@pytest.mark.parametrize("bad", ["abc", "", "nan", "inf"])
def test_non_numeric_or_non_finite_rejected(bad):
    with pytest.raises(OrderError):
        parse_row(["1", bad, "10", "standard", "Almaty", ""])


def test_incomplete_row_rejected():
    with pytest.raises(OrderError, match="неполная"):
        parse_row(["10", "2", "2"])


def test_validate_numbers_rejects_bad_input():
    validate_numbers(10, 10)
    with pytest.raises(OrderError):
        validate_numbers(-1, 10)
