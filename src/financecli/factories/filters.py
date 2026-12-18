"""Фабрики замыканий для фильтрации и конвейерной обработки транзакций."""

from typing import Any, Callable

Transaction = dict[str, Any]
TransactionOperation = Callable[[list[Transaction]], list[Transaction]]


def create_category_filter(category: str) -> TransactionOperation:
    """Возвращает функцию, оставляющую транзакции указанной категории.

    Сравнение выполняется без учёта регистра и крайних пробелов.

    Args:
        category: Название категории (например, ``"продукты"``).

    Returns:
        Функция-фильтр списка транзакций.
    """
    target = category.strip().lower()

    def filter_by_category(transactions: list[Transaction]) -> list[Transaction]:
        return [
            tx
            for tx in transactions
            if str(tx.get("category", "")).strip().lower() == target
        ]

    return filter_by_category


def create_amount_filter(min_amount: float) -> TransactionOperation:
    """Возвращает функцию, оставляющую транзакции с суммой не меньше порога.

    Args:
        min_amount: Минимальная сумма транзакции (включительно).

    Returns:
        Функция-фильтр списка транзакций.

    Raises:
        ValueError: Если ``min_amount`` отрицательно.
    """
    if min_amount < 0:
        raise ValueError("Минимальная сумма не может быть отрицательной")

    def filter_by_amount(transactions: list[Transaction]) -> list[Transaction]:
        return [
            tx
            for tx in transactions
            if float(tx.get("amount", 0.0)) >= min_amount
        ]

    return filter_by_amount


def create_date_range_filter(
    start: str | None = None,
    end: str | None = None,
) -> TransactionOperation:
    """Возвращает функцию, фильтрующую транзакции по диапазону дат (YYYY-MM-DD).

    Границы ``start`` и ``end`` включаются. Если одна из границ не задана,
    фильтрация выполняется только по второй границе.

    Args:
        start: Начальная дата в формате ``YYYY-MM-DD`` или ``None``.
        end: Конечная дата в формате ``YYYY-MM-DD`` или ``None``.

    Returns:
        Функция-фильтр списка транзакций.

    Raises:
        ValueError: Если ``start`` позже ``end``.
    """
    if start is not None and end is not None and start > end:
        raise ValueError(
            f"Начальная дата ({start}) не может быть позже конечной ({end})"
        )

    def filter_by_date_range(transactions: list[Transaction]) -> list[Transaction]:
        result: list[Transaction] = []
        for tx in transactions:
            tx_date = str(tx.get("date", ""))
            if not tx_date:
                continue
            if start is not None and tx_date < start:
                continue
            if end is not None and tx_date > end:
                continue
            result.append(tx)
        return result

    return filter_by_date_range


def create_type_filter(tx_type: str) -> TransactionOperation:
    """Возвращает функцию, оставляющую транзакции заданного типа.

    Args:
        tx_type: Тип операции (``"income"`` или ``"expense"``).

    Returns:
        Функция-фильтр списка транзакций.

    Raises:
        ValueError: Если передан неподдерживаемый тип транзакции.
    """
    normalized = tx_type.strip().lower()
    if normalized not in {"income", "expense"}:
        raise ValueError(
            f"Неподдерживаемый тип транзакции: {tx_type!r}. "
            "Ожидается 'income' или 'expense'."
        )

    def filter_by_type(transactions: list[Transaction]) -> list[Transaction]:
        return [
            tx
            for tx in transactions
            if str(tx.get("type", "")).strip().lower() == normalized
        ]

    return filter_by_type


def create_pipeline(
    filters: list[TransactionOperation],
) -> TransactionOperation:
    """Возвращает функцию, последовательно применяющую список фильтров.

    Args:
        filters: Список функций-фильтров или преобразователей.

    Returns:
        Единая функция-конвейер для списка транзакций.
    """
    steps = list(filters)

    def pipeline(transactions: list[Transaction]) -> list[Transaction]:
        result = transactions
        for operation in steps:
            result = operation(result)
        return result

    return pipeline
