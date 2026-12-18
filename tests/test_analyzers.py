"""Юнит-тесты класса FinanceTracker: магические методы, класс-методы и аналитика."""

import json

import pytest

from financecli.analyzers import FinanceTracker
from financecli.factories import create_amount_filter, create_category_filter


def test_tracker_magic_methods_len_iter_str(sample_transactions):
    tracker = FinanceTracker(sample_transactions)

    assert len(tracker) == 6
    assert list(tracker) == sample_transactions

    text = str(tracker)
    assert "FinanceTracker:" in text
    assert "Баланс: 22800.00" in text
    assert "ещё 2 шт." in text
    assert "object at 0x" not in text


def test_tracker_call_applies_filters_and_records_history(sample_transactions):
    tracker = FinanceTracker(sample_transactions)
    tracker(create_category_filter("продукты"))
    tracker(create_amount_filter(3000.0))

    assert len(tracker) == 1
    assert tracker.transactions[0]["amount"] == pytest.approx(3500.0)
    assert tracker.history() == ["filter_by_category", "filter_by_amount"]


def test_tracker_encapsulation_returns_defensive_copy(sample_transactions):
    tracker = FinanceTracker(sample_transactions)
    copy = tracker.transactions
    copy.clear()
    assert len(tracker) == 6


def test_tracker_financial_metrics_and_summary(sample_transactions):
    tracker = FinanceTracker(sample_transactions)

    assert tracker.total_income() == pytest.approx(50000.0)
    assert tracker.total_expense() == pytest.approx(27200.0)
    assert tracker.balance() == pytest.approx(22800.0)
    assert tracker.average_expense() == pytest.approx(5440.0)

    by_cat = tracker.expenses_by_category()
    assert by_cat == {
        "аренда": 15000.0,
        "продукты": 6000.0,
        "развлечения": 5000.0,
        "транспорт": 1200.0,
    }

    summary = tracker.summary()
    assert summary["count"] == 6
    assert summary["balance"] == pytest.approx(22800.0)

    formatted = tracker.format_stats()
    assert "Сводная финансовая статистика" in formatted
    assert "аренда: 15000.00" in formatted


def test_tracker_index_by_category(sample_transactions):
    tracker = FinanceTracker(sample_transactions)
    index = tracker.index_by_category()
    assert len(index["продукты"]) == 2
    assert len(index["зарплата"]) == 1


def test_tracker_from_json_and_save_json(tmp_path, sample_transactions):
    src_file = tmp_path / "tx.json"
    src_file.write_text(
        json.dumps(sample_transactions, ensure_ascii=False),
        encoding="utf-8",
    )

    tracker = FinanceTracker.from_json(src_file)
    assert isinstance(tracker, FinanceTracker)
    assert len(tracker) == 6
    assert tracker.balance() == pytest.approx(22800.0)

    out_file = tmp_path / "nested" / "out.json"
    tracker.save_json(out_file)
    loaded = json.loads(out_file.read_text(encoding="utf-8"))
    assert len(loaded) == 6


def test_tracker_from_csv_and_from_file(tmp_path):
    csv_file = tmp_path / "tx.csv"
    csv_file.write_text(
        "amount,category,date,type\n"
        "50000,зарплата,2026-11-05,income\n"
        "3500,продукты,2026-11-10,expense\n",
        encoding="utf-8",
    )

    tracker_csv = FinanceTracker.from_csv(csv_file)
    tracker_auto = FinanceTracker.from_file(csv_file)

    assert len(tracker_csv) == 2
    assert tracker_csv.balance() == pytest.approx(46500.0)
    assert tracker_auto.transactions == tracker_csv.transactions
