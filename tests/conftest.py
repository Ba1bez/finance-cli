"""Общие фикстуры и настройка пути импорта для тестов pytest."""

import sys
from pathlib import Path
from typing import Any

import pytest

ROOT_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT_DIR / "src"
for candidate in (ROOT_DIR, SRC_DIR):
    if str(candidate) not in sys.path:
        sys.path.insert(0, str(candidate))


@pytest.fixture
def sample_transactions() -> list[dict[str, Any]]:
    """Базовый набор финансовых транзакций для тестов."""
    return [
        {"amount": 50000.0, "category": "зарплата", "date": "2026-11-05", "type": "income"},
        {"amount": 15000.0, "category": "аренда", "date": "2026-11-06", "type": "expense"},
        {"amount": 3500.0, "category": "продукты", "date": "2026-11-10", "type": "expense"},
        {"amount": 1200.0, "category": "транспорт", "date": "2026-11-12", "type": "expense"},
        {"amount": 5000.0, "category": "развлечения", "date": "2026-11-15", "type": "expense"},
        {"amount": 2500.0, "category": "продукты", "date": "2026-12-01", "type": "expense"},
    ]
