"""Класс-конвейер FinancePipeline для последовательной обработки транзакций."""

import logging
from typing import Any, Callable, Iterator

from financecli.decorators import log_calls, measure_time
from financecli.factories import (
    Transaction,
    TransactionOperation,
    create_amount_filter,
    create_category_filter,
    create_date_range_filter,
    create_type_filter,
)

logger = logging.getLogger("financecli")


def build_operations(
    *,
    category: str | None = None,
    min_amount: float | None = None,
    start: str | None = None,
    end: str | None = None,
    tx_type: str | None = None,
    verbose: bool = False,
) -> list[TransactionOperation]:
    """Собирает список операций-фильтров из фабрик на основе параметров запроса.

    Args:
        category: Фильтр по категории транзакций.
        min_amount: Фильтр по минимальной сумме транзакции.
        start: Начальная дата диапазона (``YYYY-MM-DD``).
        end: Конечная дата диапазона (``YYYY-MM-DD``).
        tx_type: Тип операции (``"income"`` или ``"expense"``).
        verbose: Если ``True``, оборачивает операции в ``@log_calls`` и ``@measure_time``.

    Returns:
        Список готовых функций-операций.
    """
    operations: list[TransactionOperation] = []

    if category is not None:
        operations.append(create_category_filter(category))
    if min_amount is not None:
        operations.append(create_amount_filter(min_amount))
    if start is not None or end is not None:
        operations.append(create_date_range_filter(start=start, end=end))
    if tx_type is not None:
        operations.append(create_type_filter(tx_type))

    if verbose:
        operations = [measure_time(log_calls(op)) for op in operations]

    logger.debug("Собрано операций для конвейера: %d", len(operations))
    return operations


class FinancePipeline:
    """Конвейер последовательного применения фильтров к списку транзакций."""

    def __init__(
        self,
        operations: list[Callable[[list[Transaction]], list[Transaction]]] | None = None,
    ) -> None:
        self._operations: list[TransactionOperation] = (
            list(operations) if operations else []
        )

    def process(
        self,
        transactions: list[Transaction],
        verbose: bool = False,
    ) -> list[Transaction]:
        """Последовательно применяет все операции конвейера к списку транзакций.

        Args:
            transactions: Исходный список транзакций.
            verbose: Флаг расширенного логирования промежуточных итогов.

        Returns:
            Отфильтрованный список транзакций.
        """
        result = [dict(tx) for tx in transactions]
        if not self._operations:
            logger.warning(
                "Фильтры не заданы — данные оставлены без изменений (%d транзакций).",
                len(result),
            )
            return result

        for step_idx, operation in enumerate(self._operations, start=1):
            before = len(result)
            result = operation(result)
            op_name = getattr(operation, "__name__", repr(operation))
            balance = self._compute_balance(result)
            logger.debug(
                "[%d/%d] %s: %d -> %d транзакций, баланс %.2f (verbose=%s)",
                step_idx,
                len(self._operations),
                op_name,
                before,
                len(result),
                balance,
                verbose,
            )

        logger.info(
            "Конвейер (%d операций) завершён: осталось %d из %d транзакций",
            len(self._operations),
            len(result),
            len(transactions),
        )
        return result

    def __len__(self) -> int:
        """Возвращает количество шагов (операций) в конвейере."""
        return len(self._operations)

    def __iter__(self) -> Iterator[TransactionOperation]:
        """Итерирует по операциям конвейера."""
        return iter(self._operations)

    def __str__(self) -> str:
        """Возвращает строковое представление этапов конвейера."""
        if not self._operations:
            return "FinancePipeline: пустой конвейер (0 операций)"
        names = [getattr(op, "__name__", repr(op)) for op in self._operations]
        return f"FinancePipeline ({len(names)}): " + " -> ".join(names)

    @staticmethod
    def _compute_balance(transactions: list[dict[str, Any]]) -> float:
        """Вычисляет промежуточный баланс для списка транзакций."""
        total = 0.0
        for tx in transactions:
            amount = float(tx.get("amount", 0.0))
            if tx.get("type") == "income":
                total += amount
            else:
                total -= amount
        return round(total, 2)
