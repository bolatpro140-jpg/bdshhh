import json
from pathlib import Path

import pytest

from delivery.cli import main
from delivery.models import BatchResult, PricedOrder
from delivery.service import DeliveryService
from delivery.storage import read_rows, write_report

SAMPLE = Path(__file__).parent / "orders_sample.csv"


def test_service_skips_header_and_blank_rows():
    rows = [
        ["id", "w", "d", "k", "c", "p"],
        [],
        ["1", "10", "100", "standard", "Almaty", ""],
    ]
    result = DeliveryService().process(rows)
    assert [p.order_id for p in result.priced] == ["1"]
    assert result.errors == []


def test_service_collects_errors_instead_of_crashing():
    rows = [
        ["1", "x", "1", "standard", "Almaty", ""],
        ["2", "5", "5", "bad", "Almaty", ""],
    ]
    result = DeliveryService().process(rows)
    assert result.priced == []
    assert len(result.errors) == 2


def test_no_state_leaks_between_calls():
    """В v1 изменяемый аргумент по умолчанию log=[] копил данные между вызовами."""
    service = DeliveryService()
    row = [["1", "10", "100", "standard", "Almaty", ""]]
    first = service.process(row)
    second = service.process(row)
    assert len(first.priced) == len(second.priced) == 1


def test_batch_result_total():
    result = BatchResult(priced=[PricedOrder("a", 1.5), PricedOrder("b", 2.0)])
    assert result.total == 3.5


def test_regression_matches_v1_behaviour():
    """Эталон снят запуском legacy/delivery_v1.py на том же CSV."""
    result = DeliveryService().process(read_rows(SAMPLE))
    prices = {p.order_id: p.price for p in result.priced}
    assert prices == {
        "1": 1470.0,
        "2": 7183.93,
        "3": 1235.0,
        "4": 15137.5,
        "8": 104535.0,
        "9": 20.5,
    }
    assert result.total == pytest.approx(129581.93)
    assert len(result.errors) == 4  # id 5, 6, 7, 10


def test_storage_roundtrip(tmp_path):
    report = tmp_path / "report.json"
    result = DeliveryService().process(read_rows(SAMPLE))
    write_report(report, result)
    data = json.loads(report.read_text(encoding="utf-8"))
    assert len(data["orders"]) == 6
    assert data["total"] == pytest.approx(129581.93)


def test_cli_batch_writes_report(tmp_path, capsys):
    report = tmp_path / "out.json"
    code = main(["batch", str(SAMPLE), "--report", str(report)])
    captured = capsys.readouterr()
    assert code == 0
    assert "order 1: 1470.0" in captured.out
    assert "TOTAL:" in captured.out
    assert report.exists()


def test_cli_missing_file_returns_error(tmp_path, capsys):
    code = main(["batch", str(tmp_path / "nope.csv")])
    assert code == 1
    assert "Не удалось" in capsys.readouterr().err


def test_cli_quote_ok_and_invalid(capsys):
    assert (
        main(
            [
                "quote",
                "--weight",
                "10",
                "--distance",
                "100",
                "--kind",
                "standard",
                "--city",
                "Almaty",
            ]
        )
        == 0
    )
    assert "price: 1470.0" in capsys.readouterr().out
    assert (
        main(
            [
                "quote",
                "--weight",
                "-1",
                "--distance",
                "100",
                "--kind",
                "standard",
                "--city",
                "Almaty",
            ]
        )
        == 1
    )
