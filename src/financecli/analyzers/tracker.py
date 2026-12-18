"""Класс FinanceTracker для загрузки, фильтрации и анализа личных финансов."""

import csv
import json
import logging
from collections import defaultdict
from pathlib import Path
from typing import Any, Callable, Iterator

logger = logging.getLogger("financecli")

REQUIRED_FIELDS = ("amount", "category", "date", "type")
VALID_TYPES = {"income", "expense"}


class FinanceTracker:
    """Хранит список транзакций, применяет фильтры и рассчитывает финансовую статистику."""

    def __init__(
        self,
        transactions: list[dict[str, Any]] | None = None,
    ) -> None:
        self._transactions: list[dict[str, Any]] = (
            [dict(tx) for tx in transactions] if transactions else []
        )
        self._history: list[str] = []

    @classmethod
    def from_json(cls, path: Path | str) -> "FinanceTracker":
        """Альтернативный конструктор: загружает транзакции из JSON-файла.

        Args:
            path: Путь к входному ``.json`` файлу.

        Returns:
            Экземпляр ``FinanceTracker``.

        Raises:
            FileNotFoundError: Если файл не существует.
            IsADirectoryError: Если указан путь к директории.
            ValueError: Если структура JSON или поля транзакций некорректны.
        """
        file_path = cls._validate_input_path(Path(path))
        raw_text = file_path.read_text(encoding="utf-8")
        if not raw_text.strip():
            logger.warning(
                "Файл '%s' пуст (0 записей). Работаем с пустым списком транзакций.",
                file_path,
            )
            return cls([])

        data = json.loads(raw_text)
        if not isinstance(data, list) or not all(
            isinstance(item, dict) for item in data
        ):
            raise ValueError("Ожидался JSON-массив объектов (транзакций)")

        normalized = [cls._normalize_record(item, idx) for idx, item in enumerate(data)]
        logger.info("Загружен JSON-файл: %s (%d транзакций)", file_path, len(normalized))
        return cls(normalized)

    @classmethod
    def from_csv(cls, path: Path | str) -> "FinanceTracker":
        """Альтернативный конструктор: загружает транзакции из CSV-файла.

        Ожидаются столбцы: ``amount,category,date,type``.

        Args:
            path: Путь к входному ``.csv`` файлу.

        Returns:
            Экземпляр ``FinanceTracker``.

        Raises:
            FileNotFoundError: Если файл не существует.
            IsADirectoryError: Если указан путь к директории.
            ValueError: Если отсутствуют обязательные столбцы или данные некорректны.
        """
        file_path = cls._validate_input_path(Path(path))
        raw_text = file_path.read_text(encoding="utf-8")
        if not raw_text.strip():
            logger.warning(
                "Файл '%s' пуст (0 записей). Работаем с пустым списком транзакций.",
                file_path,
            )
            return cls([])

        lines = raw_text.splitlines()
        reader = csv.DictReader(lines)
        if reader.fieldnames is None:
            raise ValueError("CSV-файл не содержит заголовка столбцов")

        missing_cols = set(REQUIRED_FIELDS) - set(reader.fieldnames)
        if missing_cols:
            cols_str = ", ".join(sorted(missing_cols))
            raise ValueError(f"В CSV-файле отсутствуют обязательные столбцы: {cols_str}")

        normalized = [
            cls._normalize_record(row, idx)
            for idx, row in enumerate(reader)
            if any(str(v).strip() for v in row.values() if v is not None)
        ]
        logger.info("Загружен CSV-файл: %s (%d транзакций)", file_path, len(normalized))
        return cls(normalized)

    @classmethod
    def from_file(cls, path: Path | str) -> "FinanceTracker":
        """Автоматически выбирает загрузчик (``from_json`` или ``from_csv``) по расширению.

        Args:
            path: Путь к входному файлу (``.json`` или ``.csv``).

        Returns:
            Экземпляр ``FinanceTracker``.

        Raises:
            ValueError: Если расширение файла не поддерживается.
        """
        file_path = cls._validate_input_path(Path(path))
        suffix = file_path.suffix.lower()
        if suffix == ".csv":
            return cls.from_csv(file_path)
        if suffix == ".json":
            return cls.from_json(file_path)
        raise ValueError(
            f"Неподдерживаемый формат файла '{suffix or 'без расширения'}'. "
            "Поддерживаются форматы .json и .csv."
        )

    @staticmethod
    def _validate_input_path(path: Path) -> Path:
        """Проверяет существование файла и то, что путь не является директорией."""
        if not path.exists():
            raise FileNotFoundError(f"Входной файл не найден: {path}")
        if path.is_dir():
            raise IsADirectoryError(
                f"Указанный путь является директорией, а не файлом: {path}"
            )
        return path

    @staticmethod
    def _normalize_record(record: dict[str, Any], index: int) -> dict[str, Any]:
        """Валидирует и приводит одну запись транзакции к стандартному виду."""
        missing = [field for field in REQUIRED_FIELDS if field not in record]
        if missing:
            raise ValueError(
                f"Запись #{index + 1}: отсутствуют поля {', '.join(missing)}"
            )

        try:
            amount = round(float(record["amount"]), 2)
        except (TypeError, ValueError) as exc:
            raise ValueError(
                f"Запись #{index + 1}: некорректная сумма {record['amount']!r}"
            ) from exc

        if amount < 0:
            raise ValueError(
                f"Запись #{index + 1}: сумма не может быть отрицательной ({amount})"
            )

        tx_type = str(record["type"]).strip().lower()
        if tx_type not in VALID_TYPES:
            raise ValueError(
                f"Запись #{index + 1}: некорректный тип {record['type']!r} "
                "(ожидается 'income' или 'expense')"
            )

        category = str(record["category"]).strip()
        date_str = str(record["date"]).strip()
        if not category or not date_str:
            raise ValueError(
                f"Запись #{index + 1}: поля 'category' и 'date' не могут быть пустыми"
            )

        return {
            "amount": amount,
            "category": category,
            "date": date_str,
            "type": tx_type,
        }

    @property
    def transactions(self) -> list[dict[str, Any]]:
        """Возвращает копию текущего списка транзакций (инкапсуляция)."""
        return [dict(tx) for tx in self._transactions]

    def __len__(self) -> int:
        """Возвращает количество транзакций в трекере."""
        return len(self._transactions)

    def __iter__(self) -> Iterator[dict[str, Any]]:
        """Итерирует по копиям транзакций трекера."""
        for tx in self._transactions:
            yield dict(tx)

    def __call__(
        self,
        operation: Callable[[list[dict[str, Any]]], list[dict[str, Any]]],
    ) -> "FinanceTracker":
        """Применяет операцию-фильтр к транзакциям и фиксирует её в истории."""
        before = len(self._transactions)
        self._transactions = operation(self._transactions)
        op_name = getattr(operation, "__name__", repr(operation))
        self._history.append(op_name)
        logger.debug(
            "FinanceTracker: применена операция '%s' (%d -> %d транзакций)",
            op_name,
            before,
            len(self._transactions),
        )
        return self

    def __str__(self) -> str:
        """Возвращает читаемое строковое представление трекера и его итогов."""
        if not self._transactions:
            return "FinanceTracker: нет транзакций (баланс 0.00)"

        head = self._transactions[:4]
        lines = [
            f"  [{tx.get('date', '-')}] {'+' if tx.get('type') == 'income' else '-'}"
            f"{float(tx.get('amount', 0.0)):.2f} ({tx.get('category', '-')})"
            for tx in head
        ]
        tail = (
            f"\n  ... ещё {len(self._transactions) - 4} шт."
            if len(self._transactions) > 4
            else ""
        )
        body = "\n".join(lines)
        summary = (
            f"\nИтого: {len(self._transactions)} транз. | "
            f"Доход: {self.total_income():.2f} | "
            f"Расход: {self.total_expense():.2f} | "
            f"Баланс: {self.balance():.2f}"
        )
        return f"FinanceTracker:\n{body}{tail}{summary}"

    def history(self) -> list[str]:
        """Возвращает копию списка имён применённых операций."""
        return list(self._history)

    def total_income(self) -> float:
        """Возвращает общую сумму доходов."""
        total = sum(
            float(tx.get("amount", 0.0))
            for tx in self._transactions
            if tx.get("type") == "income"
        )
        return round(total, 2)

    def total_expense(self) -> float:
        """Возвращает общую сумму расходов."""
        total = sum(
            float(tx.get("amount", 0.0))
            for tx in self._transactions
            if tx.get("type") == "expense"
        )
        return round(total, 2)

    def balance(self) -> float:
        """Возвращает итоговый баланс (доходы минус расходы)."""
        return round(self.total_income() - self.total_expense(), 2)

    def expenses_by_category(self) -> dict[str, float]:
        """Группирует расходы по категориям и возвращает словарь {категория: сумма}."""
        grouped: dict[str, float] = defaultdict(float)
        for tx in self._transactions:
            if tx.get("type") == "expense":
                category = str(tx.get("category", "прочее"))
                grouped[category] += float(tx.get("amount", 0.0))
        return {
            cat: round(total, 2)
            for cat, total in sorted(grouped.items(), key=lambda item: (-item[1], item[0]))
        }

    def index_by_category(self) -> dict[str, list[dict[str, Any]]]:
        """Строит индекс транзакций по категориям для быстрого O(1)-поиска."""
        index: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for tx in self._transactions:
            key = str(tx.get("category", "")).strip().lower()
            index[key].append(tx)
        return dict(index)

    def average_expense(self) -> float:
        """Возвращает среднюю сумму одной расходной транзакции.

        При отсутствии расходов безопасно возвращает ``0.0`` без деления на ноль.
        """
        expenses = [
            float(tx.get("amount", 0.0))
            for tx in self._transactions
            if tx.get("type") == "expense"
        ]
        if not expenses:
            return 0.0
        return round(sum(expenses) / len(expenses), 2)

    def summary(self) -> dict[str, Any]:
        """Возвращает словарь со сводной финансовой статистикой."""
        income = self.total_income()
        expense = self.total_expense()
        return {
            "count": len(self._transactions),
            "total_income": income,
            "total_expense": expense,
            "balance": round(income - expense, 2),
            "average_expense": self.average_expense(),
            "expenses_by_category": self.expenses_by_category(),
        }

    def format_stats(self) -> str:
        """Форматирует сводную статистику для вывода в консоль."""
        stats = self.summary()
        if stats["count"] == 0:
            return "Статистика: транзакции отсутствуют (0 записей)."

        lines = [
            "=== Сводная финансовая статистика ===",
            f"Всего транзакций: {stats['count']}",
            f"Общий доход:      {stats['total_income']:.2f}",
            f"Общий расход:     {stats['total_expense']:.2f}",
            f"Итоговый баланс:  {stats['balance']:.2f}",
            f"Средняя трата:    {stats['average_expense']:.2f}",
        ]
        by_cat = stats["expenses_by_category"]
        if by_cat:
            lines.append("Расходы по категориям:")
            for cat, amount in by_cat.items():
                lines.append(f"  - {cat}: {amount:.2f}")
        else:
            lines.append("Расходы по категориям: отсутствуют")
        return "\n".join(lines)

    def save_json(self, path: Path | str) -> None:
        """Сохраняет текущие транзакции в JSON-файл через ``pathlib``."""
        output_path = Path(path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        serialized = json.dumps(self._transactions, ensure_ascii=False, indent=2)
        output_path.write_text(serialized, encoding="utf-8")
        logger.info(
            "Результат сохранён в файл: %s (%d транзакций)",
            output_path,
            len(self._transactions),
        )
