#!/usr/bin/env bash
set -e

# Справка CLI
python main.py --help

# Режим process: фильтрация по категории и сохранение результата
python main.py -i data/transactions.json -o data/output.json --mode process --category продукты

# Режим process с подробным выводом (--verbose) и фильтром по типу и датам
python main.py -i data/transactions.csv --mode process --type expense --start 2026-11-01 --end 2026-11-30 -v

# Режим analyze: применение фильтров через FinanceTracker с историей операций
python main.py -i data/transactions.json --mode analyze --min-amount 2000

# Режим stats: сводная статистика за ноябрь 2026
python main.py -i data/transactions.json --mode stats --start 2026-11-01 --end 2026-11-30

# Запуск тестов и расчёт покрытия кода
python -m pytest tests/ -v
coverage run --source=src/financecli -m pytest tests/
coverage report -m
