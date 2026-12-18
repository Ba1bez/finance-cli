"""Юнит-тесты фабрик-замыканий фильтрации транзакций."""

import pytest

from financecli.factories import (
    create_amount_filter,
    create_category_filter,
    create_date_range_filter,
    create_pipeline,
    create_type_filter,
)


@pytest.mark.parametrize(
    "category, expected_count",
    [
        ("продукты", 2),
        ("ПРОДУКТЫ", 2),
        ("аренда", 1),
        ("зарплата", 1),
        ("путешествия", 0),
    ],
)
def test_category_filter_matches_case_insensitively(
    sample_transactions, category, expected_count
):
    filter_fn = create_category_filter(category)
    result = filter_fn(sample_transactions)
    assert len(result) == expected_count
    assert all(tx["category"].lower() == category.lower() for tx in result)


@pytest.mark.parametrize(
    "min_amount, expected_count",
    [
        (0.0, 6),
        (3500.0, 4),
        (15000.0, 2),
        (100000.0, 0),
    ],
)
def test_amount_filter_thresholds(sample_transactions, min_amount, expected_count):
    filter_fn = create_amount_filter(min_amount)
    result = filter_fn(sample_transactions)
    assert len(result) == expected_count
    assert all(tx["amount"] >= min_amount for tx in result)


def test_amount_filter_rejects_negative_threshold():
    with pytest.raises(ValueError, match="отрицательной"):
        create_amount_filter(-10.0)


def test_date_range_filter_inclusive_bounds(sample_transactions):
    filter_fn = create_date_range_filter("2026-11-06", "2026-11-12")
    result = filter_fn(sample_transactions)
    dates = [tx["date"] for tx in result]
    assert dates == ["2026-11-06", "2026-11-10", "2026-11-12"]


def test_date_range_filter_open_bounds(sample_transactions):
    after_only = create_date_range_filter(start="2026-11-15")
    before_only = create_date_range_filter(end="2026-11-06")
    assert len(after_only(sample_transactions)) == 2
    assert len(before_only(sample_transactions)) == 2


def test_date_range_filter_invalid_order_raises():
    with pytest.raises(ValueError, match="позже конечной"):
        create_date_range_filter("2026-12-01", "2026-11-01")


def test_type_filter_income_and_expense(sample_transactions):
    incomes = create_type_filter("income")(sample_transactions)
    expenses = create_type_filter("expense")(sample_transactions)
    assert len(incomes) == 1
    assert len(expenses) == 5


def test_type_filter_invalid_type_raises():
    with pytest.raises(ValueError, match="Неподдерживаемый тип"):
        create_type_filter("transfer")


def test_factories_are_independent_closures(sample_transactions):
    low = create_amount_filter(2000.0)
    high = create_amount_filter(10000.0)
    assert len(low(sample_transactions)) == 5
    assert len(high(sample_transactions)) == 2


def test_create_pipeline_applies_filters_in_order(sample_transactions):
    pipeline = create_pipeline(
        [
            create_type_filter("expense"),
            create_date_range_filter("2026-11-01", "2026-11-30"),
            create_amount_filter(3000.0),
        ]
    )
    result = pipeline(sample_transactions)
    assert len(result) == 3
    assert {tx["category"] for tx in result} == {"аренда", "продукты", "развлечения"}
