"""Пакет фабрик-замыканий для фильтрации финансовых транзакций."""

from .filters import (
    Transaction,
    TransactionOperation,
    create_amount_filter,
    create_category_filter,
    create_date_range_filter,
    create_pipeline,
    create_type_filter,
)

__all__ = [
    "Transaction",
    "TransactionOperation",
    "create_category_filter",
    "create_amount_filter",
    "create_date_range_filter",
    "create_type_filter",
    "create_pipeline",
]
