"""CLI-утилита finance-cli: трекер и анализатор личных финансов."""

import argparse
import json
import logging
import sys
from pathlib import Path

# Добавляем src в sys.path, чтобы утилита работала сразу после git clone
SRC_DIR = Path(__file__).resolve().parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from financecli import FinancePipeline, FinanceTracker, __version__, setup_logging  # noqa: E402
from financecli.pipeline import build_operations  # noqa: E402

LOG_PATH = Path("data") / "app.log"
logger = logging.getLogger("financecli")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Разбирает аргументы командной строки."""
    parser = argparse.ArgumentParser(
        prog="finance-cli",
        description=(
            "Консольная утилита для учёта, фильтрации и анализа личных финансов "
            "(поддержка JSON и CSV)."
        ),
        epilog=(
            "Примеры запуска:\n"
            "  python main.py -i data/transactions.json --mode process --category продукты\n"
            "  python main.py -i data/transactions.json --mode analyze --min-amount 2000\n"
            "  python main.py -i data/transactions.json --mode stats --start 2026-11-01 --end 2026-11-30\n"
            "  python main.py -i data/transactions.csv --mode process --type expense -v"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "-i",
        "--input",
        required=True,
        type=str,
        help="Путь к входному файлу с транзакциями (.json или .csv, обязательный).",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="data/output.json",
        type=str,
        help="Путь к выходному JSON-файлу (по умолчанию: data/output.json).",
    )
    parser.add_argument(
        "-m",
        "--mode",
        choices=["process", "analyze", "stats"],
        default="process",
        type=str,
        help="Режим работы: process, analyze или stats (по умолчанию: process).",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Включить подробный вывод шагов выполнения (уровень DEBUG).",
    )
    parser.add_argument(
        "--category",
        type=str,
        default=None,
        help="Фильтр: оставить только транзакции указанной категории (например, продукты).",
    )
    parser.add_argument(
        "--min-amount",
        type=float,
        default=None,
        help="Фильтр: оставить транзакции с суммой не меньше указанной (например, 2000).",
    )
    parser.add_argument(
        "--start",
        type=str,
        default=None,
        help="Фильтр: начальная дата диапазона в формате YYYY-MM-DD (включительно).",
    )
    parser.add_argument(
        "--end",
        type=str,
        default=None,
        help="Фильтр: конечная дата диапазона в формате YYYY-MM-DD (включительно).",
    )
    parser.add_argument(
        "--type",
        dest="tx_type",
        choices=["income", "expense"],
        default=None,
        type=str,
        help="Фильтр: тип транзакции — income (доход) или expense (расход).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Точка входа CLI-приложения. Возвращает код выхода (0/1/2/3)."""
    args = parse_args(argv)
    setup_logging(LOG_PATH, verbose=args.verbose)
    logger.info("Запуск finance-cli v%s с аргументами: %s", __version__, vars(args))

    input_path = Path(args.input)
    output_path = Path(args.output)

    try:
        tracker = FinanceTracker.from_file(input_path)
    except (FileNotFoundError, IsADirectoryError) as exc:
        logger.error("%s", exc)
        return 1
    except PermissionError:
        logger.error("Нет прав на чтение файла: %s", input_path)
        return 1
    except (json.JSONDecodeError, ValueError) as exc:
        logger.error("Некорректные входные данные в '%s': %s", input_path, exc)
        return 3

    try:
        operations = build_operations(
            category=args.category,
            min_amount=args.min_amount,
            start=args.start,
            end=args.end,
            tx_type=args.tx_type,
            verbose=args.verbose,
        )
    except ValueError as exc:
        logger.error("Некорректные параметры фильтрации: %s", exc)
        return 3

    if args.mode == "stats":
        if operations:
            pipeline = FinancePipeline(operations)
            tracker = FinanceTracker(
                pipeline.process(tracker.transactions, verbose=args.verbose)
            )
        print(tracker.format_stats())
        logger.info("Выведена сводная статистика по %d транзакциям", len(tracker))
        return 0

    if args.mode == "analyze":
        if not operations:
            logger.warning("Режим analyze запущен без фильтров.")
        else:
            for operation in operations:
                tracker(operation)
        print(tracker)
        print(f"История операций: {tracker.history()}")
        result_tracker = tracker
    else:
        pipeline = FinancePipeline(operations)
        processed = pipeline.process(tracker.transactions, verbose=args.verbose)
        result_tracker = FinanceTracker(processed)

    try:
        result_tracker.save_json(output_path)
    except PermissionError:
        logger.error("Нет прав на запись выходного файла: %s", output_path)
        return 2
    except OSError as exc:
        logger.error("Ошибка ввода-вывода при сохранении '%s': %s", output_path, exc)
        return 2

    print(
        f"Готово! Обработано транзакций: {len(result_tracker)} "
        f"(баланс: {result_tracker.balance():.2f}). "
        f"Результат сохранён в {output_path}"
    )
    logger.info("Работа успешно завершена (код 0)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
