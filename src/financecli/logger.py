"""Настройка логирования проекта finance-cli."""

import logging
from pathlib import Path


def setup_logging(log_file: Path, verbose: bool = False) -> logging.Logger:
    """Настраивает логирование одновременно в консоль и в файл (режим дозаписи).

    Args:
        log_file: Путь к файлу журнала (например, ``data/app.log``).
        verbose: Если ``True``, в консоль выводятся сообщения начиная с ``DEBUG``,
            иначе — начиная с ``INFO``.

    Returns:
        Настроенный экземпляр ``logging.Logger`` с именем ``"financecli"``.
    """
    logger = logging.getLogger("financecli")
    logger.setLevel(logging.DEBUG)
    logger.handlers.clear()

    console_level = logging.DEBUG if verbose else logging.INFO
    formatter = logging.Formatter(
        "[%(asctime)s] [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    console_handler = logging.StreamHandler()
    console_handler.setLevel(console_level)
    console_handler.setFormatter(formatter)

    log_file.parent.mkdir(parents=True, exist_ok=True)
    file_handler = logging.FileHandler(log_file, mode="a", encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    return logger
