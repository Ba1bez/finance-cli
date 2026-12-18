"""Юнит-тесты класса FinancePipeline и функции build_operations."""

import pytest

from financecli.factories import (
    create_amount_filter,
    create_category_filter,
    create_date_range_filter,
)
from financecli.pipeline import FinancePipeline, build_operations


def test_pipeline_len_iter_str():
    ops = [
        create_category_filter("продукты"),
        create_amount_filter(2000.0),
    ]
    pipeline = FinancePipeline(ops)

    assert len(pipeline) == 2
    assert list(pipeline) == ops
    assert "FinancePipeline (2):" in str(pipeline)
    assert "filter_by_category" in str(pipeline)


def test_pipeline_process_applies_filters_sequentially(sample_transactions):
    pipeline = FinancePipeline(
        [
            create_date_range_filter("2026-11-01", "2026-11-30"),
            create_category_filter("продукты"),
            create_amount_filter(3000.0),
        ]
    )
    result = pipeline.process(sample_transactions, verbose=True)

    assert len(result) == 1
    assert result[0]["amount"] == pytest.approx(3500.0)
    assert result[0]["date"] == "2026-11-10"


def test_build_operations_creates_requested_filters_and_wraps_verbose(
    sample_transactions,
):
    ops_plain = build_operations(
        category="продукты",
        min_amount=2000.0,
        start="2026-11-01",
        end="2026-12-31",
        tx_type="expense",
        verbose=False,
    )
    assert len(ops_plain) == 4
    assert len(FinancePipeline(ops_plain).process(sample_transactions)) == 2

    ops_verbose = build_operations(category="продукты", verbose=True)
    assert len(ops_verbose) == 1
    assert hasattr(ops_verbose[0], "last_duration")
    result = FinancePipeline(ops_verbose).process(sample_transactions, verbose=True)
    assert len(result) == 2
