"""Декораторы для логирования, подсчёта вызовов, замера времени и кэширования."""

import json
import logging
import time
from functools import wraps
from typing import Any, Callable

logger = logging.getLogger("financecli")


def log_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    """Логирует имя функции, аргументы и результат каждого вызова (DEBUG).

    При возникновении исключения записывает ошибку на уровне ``ERROR`` и
    пробрасывает её дальше.
    """

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        args_repr = [repr(a) for a in args]
        kwargs_repr = [f"{key}={value!r}" for key, value in kwargs.items()]
        signature = ", ".join(args_repr + kwargs_repr)

        logger.debug("Вызов %s(%s)", func.__name__, signature)
        try:
            result = func(*args, **kwargs)
            logger.debug("%s вернула %r", func.__name__, result)
            return result
        except Exception as exc:
            logger.error(
                "%s выбросила %s: %s",
                func.__name__,
                type(exc).__name__,
                exc,
            )
            raise

    return wrapper


def count_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    """Считает количество вызовов декорированной функции в ``call_count``."""

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        wrapper.call_count += 1  # type: ignore[attr-defined]
        return func(*args, **kwargs)

    wrapper.call_count = 0  # type: ignore[attr-defined]
    return wrapper


def retry(
    times: int = 3,
) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Фабрика декораторов: повторяет вызов функции при исключении до ``times`` раз.

    Args:
        times: Максимальное число попыток (должно быть >= 1).

    Raises:
        ValueError: Если ``times < 1``.
    """
    if times < 1:
        raise ValueError("Количество попыток должно быть не меньше 1")

    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_exc: Exception | None = None
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as exc:
                    last_exc = exc
                    logger.warning(
                        "%s: попытка %d/%d упала (%s: %s)",
                        func.__name__,
                        attempt,
                        times,
                        type(exc).__name__,
                        exc,
                    )
            assert last_exc is not None
            raise last_exc

        return wrapper

    return decorator


def measure_time(func: Callable[..., Any]) -> Callable[..., Any]:
    """Новый декоратор: измеряет время выполнения функции и логирует его (DEBUG).

    Сохраняет длительность последнего вызова в секундах в атрибуте
    ``last_duration``.
    """

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            elapsed = time.perf_counter() - start
            wrapper.last_duration = elapsed  # type: ignore[attr-defined]
            logger.debug(
                "%s выполнена за %.6f сек (%.3f мс)",
                func.__name__,
                elapsed,
                elapsed * 1000.0,
            )

    wrapper.last_duration = 0.0  # type: ignore[attr-defined]
    return wrapper


def cache_result(func: Callable[..., Any]) -> Callable[..., Any]:
    """Новый декоратор: кэширует результат функции по сериализованным аргументам.

    Поддерживает нехэшируемые аргументы (например, списки словарей транзакций).
    Хранит счётчики ``cache_hits``, ``cache_misses`` и метод ``clear_cache()``.
    """
    cache: dict[str, Any] = {}

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        key = json.dumps(
            {"args": args, "kwargs": kwargs},
            sort_keys=True,
            ensure_ascii=False,
            default=str,
        )
        if key in cache:
            wrapper.cache_hits += 1  # type: ignore[attr-defined]
            logger.debug("%s: попадание в кэш (hits=%d)", func.__name__, wrapper.cache_hits)  # type: ignore[attr-defined]
            return cache[key]

        wrapper.cache_misses += 1  # type: ignore[attr-defined]
        result = func(*args, **kwargs)
        cache[key] = result
        return result

    def clear_cache() -> None:
        """Очищает кэш и сбрасывает счётчики попаданий/промахов."""
        cache.clear()
        wrapper.cache_hits = 0  # type: ignore[attr-defined]
        wrapper.cache_misses = 0  # type: ignore[attr-defined]

    wrapper.cache_hits = 0  # type: ignore[attr-defined]
    wrapper.cache_misses = 0  # type: ignore[attr-defined]
    wrapper.clear_cache = clear_cache  # type: ignore[attr-defined]
    return wrapper
