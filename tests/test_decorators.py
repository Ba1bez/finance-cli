"""Юнит-тесты декораторов: log_calls, count_calls, retry, measure_time, cache_result."""

import logging

import pytest

from financecli.decorators import (
    cache_result,
    count_calls,
    log_calls,
    measure_time,
    retry,
)


def test_log_calls_logs_invocation_and_result(caplog):
    @log_calls
    def add(a: int, b: int) -> int:
        return a + b

    with caplog.at_level(logging.DEBUG, logger="financecli"):
        assert add(2, 3) == 5

    assert "Вызов add(2, 3)" in caplog.text
    assert "add вернула 5" in caplog.text


def test_log_calls_logs_error_and_reraises(caplog):
    @log_calls
    def fail() -> None:
        raise ValueError("ошибка расчёта")

    with caplog.at_level(logging.ERROR, logger="financecli"):
        with pytest.raises(ValueError, match="ошибка расчёта"):
            fail()

    assert "fail выбросила ValueError" in caplog.text


def test_count_calls_counts_independently():
    @count_calls
    def alpha() -> str:
        return "a"

    @count_calls
    def beta() -> str:
        return "b"

    alpha()
    alpha()
    beta()

    assert alpha.call_count == 2
    assert beta.call_count == 1


def test_retry_succeeds_after_temporary_failures():
    state = {"attempts": 0}

    @retry(3)
    def flaky() -> str:
        state["attempts"] += 1
        if state["attempts"] < 3:
            raise RuntimeError("временный сбой")
        return "ok"

    assert flaky() == "ok"
    assert state["attempts"] == 3


def test_retry_raises_after_exhausting_attempts():
    @retry(2)
    def always_fails() -> None:
        raise OSError("сеть недоступна")

    with pytest.raises(OSError, match="сеть недоступна"):
        always_fails()


def test_retry_rejects_non_positive_times():
    with pytest.raises(ValueError, match="не меньше 1"):
        retry(0)


def test_measure_time_records_duration_and_logs(caplog):
    @measure_time
    def compute(n: int) -> int:
        return sum(range(n))

    with caplog.at_level(logging.DEBUG, logger="financecli"):
        result = compute(1000)

    assert result == 499500
    assert compute.last_duration >= 0.0
    assert "compute выполнена за" in caplog.text


def test_cache_result_caches_unhashable_arguments_and_clears():
    calls = {"count": 0}

    @cache_result
    def sum_amounts(items: list[dict[str, float]]) -> float:
        calls["count"] += 1
        return sum(item["amount"] for item in items)

    payload = [{"amount": 100.0}, {"amount": 250.0}]
    assert sum_amounts(payload) == pytest.approx(350.0)
    assert sum_amounts(payload) == pytest.approx(350.0)
    assert calls["count"] == 1
    assert sum_amounts.cache_misses == 1
    assert sum_amounts.cache_hits == 1

    sum_amounts.clear_cache()
    assert sum_amounts.cache_hits == 0
    assert sum_amounts(payload) == pytest.approx(350.0)
    assert calls["count"] == 2


def test_decorators_preserve_function_metadata():
    @measure_time
    @cache_result
    @log_calls
    @count_calls
    def sample() -> int:
        """Тестовая документация."""
        return 42

    assert sample.__name__ == "sample"
    assert sample.__doc__ == "Тестовая документация."
