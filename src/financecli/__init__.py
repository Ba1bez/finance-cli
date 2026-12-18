"""Пакет financecli для фильтрации и анализа личных финансов."""

__version__ = "1.0.0"

from .analyzers import FinanceTracker
from .decorators import cache_result, count_calls, log_calls, measure_time, retry
from .factories import (
    create_amount_filter,
    create_category_filter,
    create_date_range_filter,
    create_pipeline,
    create_type_filter,
)
from .logger import setup_logging
from .pipeline import FinancePipeline

__all__ = [
    "FinanceTracker",
    "FinancePipeline",
    "create_category_filter",
    "create_amount_filter",
    "create_date_range_filter",
    "create_type_filter",
    "create_pipeline",
    "log_calls",
    "count_calls",
    "retry",
    "measure_time",
    "cache_result",
    "setup_logging",
    "__version__",
]
