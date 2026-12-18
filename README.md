# finance-cli — Трекер личных финансов

Консольная утилита (CLI) на Python для учёта, фильтрации и анализа доходов и расходов. Поддерживает входные данные в форматах **JSON** и **CSV**, конвейерную фильтрацию, расчёт итогового баланса и структуры расходов по категориям, логирование в консоль и файл, а также профилирование и модульное тестирование.

* **Предметная область:** № 2 — Трекер личных финансов (`list[dict]`)
* **Автор:** Мочалов Эдуард
* **Группа:** ИТ-2
* **Репозиторий:** https://github.com/Ba1bez/finance-cli
* **Версия:** 1.0.0

---

## Возможности

* Загрузка транзакций из `.json` (`FinanceTracker.from_json`) и `.csv` (`FinanceTracker.from_csv`) с валидацией полей.
* Фабрики-замыкания для фильтрации по категории, минимальной сумме, диапазону дат и типу операции (`income`/`expense`), а также композиция фильтров через `create_pipeline`.
* Декораторы `@log_calls`, `@count_calls`, `@retry`, а также новые декораторы `@measure_time` (замер времени выполнения) и `@cache_result` (кэширование результатов).
* Три режима работы CLI: `process` (конвейерная обработка и сохранение), `analyze` (пошаговый анализ через `FinanceTracker` с историей операций) и `stats` (сводная финансовая статистика).
* Логирование уровней `DEBUG` / `INFO` / `WARNING` / `ERROR` одновременно в консоль и файл `data/app.log` (режим дозаписи `"a"`).

---

## Структура каталогов

```text
finance-cli/
├── README.md                  # описание проекта и инструкции по запуску
├── REPORT.md                  # итоговый отчёт по проекту
├── LICENSE                    # лицензия MIT
├── requirements.txt           # зависимости для разработки и тестов
├── .gitignore                 # исключения Git
├── main.py                    # точка входа CLI (argparse)
├── presentation.pptx          # презентация проекта (PowerPoint, 10 слайдов)
├── data/
│   ├── transactions.json      # пример входных данных в JSON
│   ├── transactions.csv       # пример входных данных в CSV
│   ├── output.json            # результат обработки (в .gitignore)
│   └── app.log                # журнал работы утилиты (в .gitignore)
├── src/
│   └── financecli/
│       ├── __init__.py        # реэкспорт публичного API + __version__
│       ├── logger.py          # настройка логирования (консоль + файл)
│       ├── factories/
│       │   ├── __init__.py
│       │   └── filters.py     # фабрики-замыкания фильтров и create_pipeline
│       ├── decorators/
│       │   ├── __init__.py
│       │   └── tools.py       # декораторы log_calls, count_calls, retry, measure_time, cache_result
│       ├── analyzers/
│       │   ├── __init__.py
│       │   └── tracker.py     # класс FinanceTracker (@classmethod + магические методы)
│       └── pipeline/
│           ├── __init__.py
│           └── processor.py   # класс-конвейер FinancePipeline и build_operations
├── tests/
│   ├── __init__.py
│   ├── conftest.py            # фикстуры pytest и настройка sys.path
│   ├── test_factories.py      # тесты фабрик-замыканий
│   ├── test_decorators.py     # тесты декораторов
│   ├── test_analyzers.py      # тесты FinanceTracker
│   ├── test_pipeline.py       # тесты FinancePipeline
│   └── test_edge_cases.py     # тесты граничных случаев, логирования и CLI
└── examples/
    └── demo_usage.sh          # скрипт с примерами запуска
```

---

## Формат входных данных

Каждая транзакция содержит четыре обязательных поля:

| Поле | Тип | Описание |
|---|---|---|
| `amount` | `float` | Сумма транзакции (`>= 0`) |
| `category` | `str` | Категория (например, `зарплата`, `продукты`, `аренда`) |
| `date` | `str` | Дата операции в формате ISO `YYYY-MM-DD` |
| `type` | `str` | Тип операции: `income` (доход) или `expense` (расход) |

### Пример `data/transactions.json`

```json
[
  {"amount": 50000.0, "category": "зарплата", "date": "2026-11-05", "type": "income"},
  {"amount": 15000.0, "category": "аренда", "date": "2026-11-06", "type": "expense"},
  {"amount": 3500.0, "category": "продукты", "date": "2026-11-10", "type": "expense"},
  {"amount": 1200.0, "category": "транспорт", "date": "2026-11-12", "type": "expense"},
  {"amount": 5000.0, "category": "развлечения", "date": "2026-11-15", "type": "expense"}
]
```

### Пример `data/transactions.csv`

```csv
amount,category,date,type
50000.0,зарплата,2026-11-05,income
15000.0,аренда,2026-11-06,expense
3500.0,продукты,2026-11-10,expense
```

---

## Установка зависимостей

Для работы самой утилиты достаточно стандартной библиотеки Python 3.10+. Для запуска тестов и измерения покрытия кода установите dev-зависимости:

```bash
pip install -r requirements.txt
```

---

## Аргументы CLI

| Аргумент | Короткий | Тип | Обязательный | По умолчанию | Описание |
|---|:---:|---|:---:|---|---|
| `--input` | `-i` | `str` | Да | — | Путь к входному файлу (`.json` или `.csv`) |
| `--output` | `-o` | `str` | Нет | `data/output.json` | Путь к выходному JSON-файлу |
| `--mode` | `-m` | `str` | Нет | `process` | Режим работы: `process`, `analyze`, `stats` |
| `--verbose` | `-v` | флаг | Нет | `False` | Включить подробный вывод уровня `DEBUG` в консоль |
| `--category` | — | `str` | Нет | `None` | Фильтр по категории транзакции (без учёта регистра) |
| `--min-amount` | — | `float` | Нет | `None` | Фильтр по минимальной сумме транзакции |
| `--start` | — | `str` | Нет | `None` | Начальная дата диапазона (`YYYY-MM-DD`, включительно) |
| `--end` | — | `str` | Нет | `None` | Конечная дата диапазона (`YYYY-MM-DD`, включительно) |
| `--type` | — | `str` | Нет | `None` | Фильтр по типу операции (`income` или `expense`) |

### Коды выхода

* `0` — успешное выполнение.
* `1` — входной файл не найден, указана директория вместо файла или нет прав на чтение.
* `2` — ошибка записи выходного файла (`PermissionError` / `OSError`).
* `3` — некорректный формат входных данных (JSON/CSV) или ошибочные параметры фильтрации.

---

## Примеры запуска

```bash
# 1. Вывод справки по всем параметрам
python main.py --help

# 2. Режим process: фильтрация по категории и сохранение в data/output.json
python main.py -i data/transactions.json -o data/output.json --mode process --category продукты

# 3. Режим analyze: фильтрация через FinanceTracker с выводом истории операций
python main.py -i data/transactions.json --mode analyze --min-amount 2000

# 4. Режим stats: сводная статистика доходов, расходов и категорий за ноябрь 2026
python main.py -i data/transactions.json --mode stats --start 2026-11-01 --end 2026-11-30

# 5. Работа с CSV-файлом и подробным DEBUG-выводом (-v)
python main.py -i data/transactions.csv --mode process --type expense --start 2026-11-01 --end 2026-11-30 -v
```

---

## Тестирование и покрытие кода

Запуск полного набора юнит-тестов (42 теста):

```bash
python -m pytest tests/ -v
```

Измерение покрытия кода через `coverage` (текущее покрытие — **99%**):

```bash
coverage run --source=src/financecli -m pytest tests/
coverage report -m
```

---

## Профилирование

Профилирование всех трёх режимов через `cProfile`:

```bash
python -m cProfile -s cumulative main.py -i data/transactions.json --mode process --category продукты
python -m cProfile -s cumulative main.py -i data/transactions.json --mode analyze --min-amount 2000
python -m cProfile -s cumulative main.py -i data/transactions.json --mode stats --start 2026-11-01 --end 2026-11-30
```

Микробенчмарк фабрик-фильтров через `timeit`:

```bash
python -c "import sys, timeit; sys.path.insert(0, 'src'); from financecli import FinanceTracker, create_category_filter, create_amount_filter; data = FinanceTracker.from_json('data/transactions.json').transactions; print('category:', timeit.timeit(lambda: create_category_filter('продукты')(data), number=1000)); print('amount:', timeit.timeit(lambda: create_amount_filter(2000.0)(data), number=1000))"
```

Подробные результаты тестирования и профилирования приведены в файле [REPORT.md](REPORT.md).
