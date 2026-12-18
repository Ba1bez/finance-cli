"""Пакет конвейера обработки финансовых транзакций."""

from .processor import FinancePipeline, build_operations

__all__ = ["FinancePipeline", "build_operations"]
