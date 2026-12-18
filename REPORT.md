# Итоговый проект: `finance-cli` — Трекер личных финансов



---

## 1. Титульная часть

| Поле | Значение |
|---|---|
| Название проекта | `finance-cli` — Трекер личных финансов |
| Предметная область | Трекер личных финансов (область № 2) |
| Автор | Мочалов Эдуард |
| Группа | ИТ-2 |
| Репозиторий | https://github.com/Ba1bez/finance-cli |
| Дата сдачи | 12.12.2026 |
| Версия | 1.0.0 |

---

## 2. Описание предметной области

### 2.1. Что делает проект

`finance-cli` — консольное приложение для учёта, фильтрации и анализа личных доходов и расходов. Утилита загружает финансовые транзакции из файлов JSON или CSV, позволяет фильтровать записи по категории, минимальной сумме, диапазону дат и типу операции (`income`/`expense`), а также рассчитывает общий доход, общий расход, итоговый баланс, среднюю трату и разбивку расходов по категориям. Приложение предназначено для пользователей, которым нужен быстрый, воспроизводимый и легко автоматизируемый инструмент контроля личного бюджета из командной строки.

### 2.2. Какие данные обрабатываются

| Поле | Тип | Описание |
|---|---|---|
| `amount` | `float` | Сумма транзакции (неотрицательное число, округляется до 2 знаков) |
| `category` | `str` | Название категории операции (например, `зарплата`, `аренда`, `продукты`) |
| `date` | `str` | Дата совершения транзакции в формате ISO `YYYY-MM-DD` |
| `type` | `str` | Тип финансовой операции: `income` (доход) или `expense` (расход) |

Формат входного файла: `.json` (основной) и `.csv` (дополнительный, поддерживается автоматически по расширению).

Обоснование выбора формата: каждая финансовая транзакция представляет собой структурированную запись с разнотипными полями (числовая сумма и строковые атрибуты), поэтому для хранения и экспорта оптимален формат **JSON** (входит в стандартную библиотеку Python и сохраняет типы данных без потерь). Дополнительно реализована поддержка **CSV**, так как банковские выписки и электронные таблицы часто экспортируются именно в табличном виде.

### 2.3. Пример входных данных

Файл `data/transactions.json`:

```json
[
  {"amount": 50000.0, "category": "зарплата", "date": "2026-11-05", "type": "income"},
  {"amount": 15000.0, "category": "аренда", "date": "2026-11-06", "type": "expense"},
  {"amount": 3500.0, "category": "продукты", "date": "2026-11-10", "type": "expense"},
  {"amount": 1200.0, "category": "транспорт", "date": "2026-11-12", "type": "expense"},
  {"amount": 5000.0, "category": "развлечения", "date": "2026-11-15", "type": "expense"},
  {"amount": 12000.0, "category": "фриланс", "date": "2026-11-18", "type": "income"}
]
```

Файл `data/transactions.csv`:

```csv
amount,category,date,type
50000.0,зарплата,2026-11-05,income
15000.0,аренда,2026-11-06,expense
3500.0,продукты,2026-11-10,expense
```

---

## 3. Архитектура проекта

### 3.1. Структура каталогов

```text
finance-cli/
├── README.md
├── REPORT.md
├── LICENSE
├── requirements.txt
├── .gitignore
├── main.py
├── presentation.pptx
├── data/
│   ├── transactions.json
│   ├── transactions.csv
│   ├── output.json
│   └── app.log
├── src/
│   └── financecli/
│       ├── __init__.py
│       ├── logger.py
│       ├── factories/
│       │   ├── __init__.py
│       │   └── filters.py
│       ├── decorators/
│       │   ├── __init__.py
│       │   └── tools.py
│       ├── analyzers/
│       │   ├── __init__.py
│       │   └── tracker.py
│       └── pipeline/
│           ├── __init__.py
│           └── processor.py
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_factories.py
│   ├── test_decorators.py
│   ├── test_analyzers.py
│   ├── test_pipeline.py
│   └── test_edge_cases.py
└── examples/
    └── demo_usage.sh
```

### 3.2. Описание модулей

| Модуль | Назначение | Связь с ЛР |
|---|---|:---:|
| `factories/` | Фабрики-замыкания для фильтрации транзакций и `create_pipeline` | ЛР 8 |
| `decorators/` | Декораторы логирования, подсчёта вызовов, повторов, замера времени и кэширования | ЛР 8 |
| `analyzers/` | Класс `FinanceTracker` с инкапсуляцией, магическими методами и `@classmethod` | ЛР 7, 9 |
| `pipeline/` | Класс-конвейер `FinancePipeline` и сборщик фильтров `build_operations` | ЛР 8 |
| `logger.py` | Функция `setup_logging()` для одновременного логирования в консоль и файл | ЛР 11 |
| `main.py` | CLI-интерфейс на `argparse`, обработка ошибок и коды выхода `0/1/2/3` | ЛР 10 |
| `tests/` | Набор из 42 юнит-тестов на `pytest` и расчёт покрытия через `coverage` | ЛР 12 |

### 3.3. Реализованные компоненты

**Фабрики-замыкания (`src/financecli/factories/filters.py`):**
- `create_category_filter(category)` — фильтрация транзакций по категории (без учёта регистра).
- `create_amount_filter(min_amount)` — фильтрация транзакций с суммой не ниже порога `min_amount`.
- `create_date_range_filter(start, end)` — фильтрация по диапазону дат (`YYYY-MM-DD`, границы включительно).
- `create_type_filter(tx_type)` — фильтрация по типу операции (`income` / `expense`).
- `create_pipeline(filters)` — конвейерная фабрика, объединяющая список фильтров в одну функцию.

**Декораторы (`src/financecli/decorators/tools.py`, все используют `@functools.wraps`):**
- `@log_calls` — логирование вызовов, аргументов, результата (`DEBUG`) и исключений (`ERROR`).
- `@count_calls` — подсчёт числа вызовов функции в атрибуте `call_count`.
- `@retry(times)` — повтор вызова при исключении с записью предупреждений (`WARNING`).
- `@measure_time` *(новый декоратор)* — измерение времени выполнения через `time.perf_counter()`, запись длительности в `last_duration` и логирование в `DEBUG`.
- `@cache_result` *(новый декоратор)* — кэширование результатов с поддержкой нехэшируемых аргументов, счётчиками `cache_hits`/`cache_misses` и методом `clear_cache()`.

**Класс-методы (`src/financecli/analyzers/tracker.py`):**
- `FinanceTracker.from_json(path)` — альтернативный конструктор из JSON-файла через `cls(...)`.
- `FinanceTracker.from_csv(path)` — альтернативный конструктор из CSV-файла через `cls(...)`.
- `FinanceTracker.from_file(path)` — автоматический выбор загрузчика по расширению (`.json`/`.csv`).

**Магические методы (`FinanceTracker` и `FinancePipeline`):**
- `__len__` — количество транзакций / операций в конвейере.
- `__str__` — читаемое текстовое представление с итоговыми показателями.
- `__call__` — применение операции-фильтра к `FinanceTracker` с фиксацией в истории.
- `__iter__` — итерация по копиям транзакций и по операциям конвейера.

### 3.4. Аргументы CLI

| Аргумент | Короткий | Тип | Назначение |
|---|:---:|---|---|
| `--input` | `-i` | `str` | путь к входному файлу (`.json` или `.csv`, обязательный) |
| `--output` | `-o` | `str` | путь к выходному JSON-файлу (по умолчанию `data/output.json`) |
| `--mode` | `-m` | `str` | режим работы (`process` / `analyze` / `stats`, `choices` заданы) |
| `--verbose` | `-v` | флаг | переключение уровня вывода в консоль с `INFO` на `DEBUG` |
| `--category` | — | `str` | фильтрация транзакций по категории |
| `--min-amount` | — | `float` | фильтрация транзакций по минимальной сумме |
| `--start` | — | `str` | начальная дата диапазона (`YYYY-MM-DD`) |
| `--end` | — | `str` | конечная дата диапазона (`YYYY-MM-DD`) |
| `--type` | — | `str` | фильтрация по типу операции (`income` / `expense`) |

---

## 4. Результаты тестирования

### 4.1. Сводка тестов

| Показатель | Значение |
|---|:---:|
| Всего тестов | 42 |
| Пройдено | 42 |
| Провалено | 0 |
| Покрытие кода | 99% |

### 4.2. Вывод запуска тестов

```text
============================= test session starts =============================
platform win32 -- Python 3.14.5, pytest-9.2.0, pluggy-1.7.0
rootdir: F:\LabPyEnd
collecting ... collected 42 items

tests/test_analyzers.py::test_tracker_magic_methods_len_iter_str PASSED  [  2%]
tests/test_analyzers.py::test_tracker_call_applies_filters_and_records_history PASSED [  4%]
tests/test_analyzers.py::test_tracker_encapsulation_returns_defensive_copy PASSED [  7%]
tests/test_analyzers.py::test_tracker_financial_metrics_and_summary PASSED [  9%]
tests/test_analyzers.py::test_tracker_index_by_category PASSED           [ 11%]
tests/test_analyzers.py::test_tracker_from_json_and_save_json PASSED     [ 14%]
tests/test_analyzers.py::test_tracker_from_csv_and_from_file PASSED      [ 16%]
tests/test_decorators.py::test_log_calls_logs_invocation_and_result PASSED [ 19%]
tests/test_decorators.py::test_log_calls_logs_error_and_reraises PASSED  [ 21%]
tests/test_decorators.py::test_count_calls_counts_independently PASSED   [ 23%]
tests/test_decorators.py::test_retry_succeeds_after_temporary_failures PASSED [ 26%]
tests/test_decorators.py::test_retry_raises_after_exhausting_attempts PASSED [ 28%]
tests/test_decorators.py::test_retry_rejects_non_positive_times PASSED   [ 30%]
tests/test_decorators.py::test_measure_time_records_duration_and_logs PASSED [ 33%]
tests/test_decorators.py::test_cache_result_caches_unhashable_arguments_and_clears PASSED [ 35%]
tests/test_decorators.py::test_decorators_preserve_function_metadata PASSED [ 38%]
tests/test_edge_cases.py::test_empty_inputs_for_factories_tracker_and_pipeline PASSED [ 40%]
tests/test_edge_cases.py::test_average_expense_without_expenses_avoids_zero_division PASSED [ 42%]
tests/test_edge_cases.py::test_missing_keys_in_transactions_do_not_crash_filters PASSED [ 45%]
tests/test_edge_cases.py::test_from_json_and_from_csv_error_cases PASSED [ 47%]
tests/test_edge_cases.py::test_setup_logging_writes_to_file_in_append_mode PASSED [ 50%]
tests/test_edge_cases.py::test_cli_main_modes_and_exit_codes PASSED      [ 52%]
tests/test_factories.py::test_category_filter_matches_case_insensitively[продукты-2] PASSED [ 54%]
tests/test_factories.py::test_category_filter_matches_case_insensitively[ПРОДУКТЫ-2] PASSED [ 57%]
tests/test_factories.py::test_category_filter_matches_case_insensitively[аренда-1] PASSED [ 59%]
tests/test_factories.py::test_category_filter_matches_case_insensitively[зарплата-1] PASSED [ 61%]
tests/test_factories.py::test_category_filter_matches_case_insensitively[путешествия-0] PASSED [ 64%]
tests/test_factories.py::test_amount_filter_thresholds[0.0-6] PASSED     [ 66%]
tests/test_factories.py::test_amount_filter_thresholds[3500.0-4] PASSED  [ 69%]
tests/test_factories.py::test_amount_filter_thresholds[15000.0-2] PASSED [ 71%]
tests/test_factories.py::test_amount_filter_thresholds[100000.0-0] PASSED [ 73%]
tests/test_factories.py::test_amount_filter_rejects_negative_threshold PASSED [ 76%]
tests/test_factories.py::test_date_range_filter_inclusive_bounds PASSED  [ 78%]
tests/test_factories.py::test_date_range_filter_open_bounds PASSED       [ 80%]
tests/test_factories.py::test_date_range_filter_invalid_order_raises PASSED [ 83%]
tests/test_factories.py::test_type_filter_income_and_expense PASSED      [ 85%]
tests/test_factories.py::test_type_filter_invalid_type_raises PASSED     [ 88%]
tests/test_factories.py::test_factories_are_independent_closures PASSED  [ 90%]
tests/test_factories.py::test_create_pipeline_applies_filters_in_order PASSED [ 92%]
tests/test_pipeline.py::test_pipeline_len_iter_str PASSED                [ 95%]
tests/test_pipeline.py::test_pipeline_process_applies_filters_sequentially PASSED [ 97%]
tests/test_pipeline.py::test_build_operations_creates_requested_filters_and_wraps_verbose PASSED [100%]

============================= 42 passed in 1.14s ==============================
```

### 4.3. Отчёт о покрытии кода

Команды:
```bash
coverage run --source=src/financecli -m pytest tests/
coverage report -m
```

Вывод:
```text
Name                                    Stmts   Miss  Cover   Missing
---------------------------------------------------------------------
src\financecli\__init__.py                  7      0   100%
src\financecli\analyzers\__init__.py        2      0   100%
src\financecli\analyzers\tracker.py       153      5    97%   91, 146, 152-153, 172
src\financecli\decorators\__init__.py       2      0   100%
src\financecli\decorators\tools.py         77      0   100%
src\financecli\factories\__init__.py        2      0   100%
src\financecli\factories\filters.py        45      0   100%
src\financecli\logger.py                   18      0   100%
src\financecli\pipeline\__init__.py         2      0   100%
src\financecli\pipeline\processor.py       53      0   100%
---------------------------------------------------------------------
TOTAL                                     361      5    99%
```

### 4.4. Что покрывают тесты

| Модуль | Количество тестов | Что проверяется |
|---|:---:|---|
| Фабрики (`test_factories.py`) | 17 | фильтрация по категории/сумме/датам/типу, независимость замыканий, `create_pipeline`, валидация аргументов |
| Декораторы (`test_decorators.py`) | 9 | `@log_calls` (успех и ошибка), `@count_calls`, `@retry`, `@measure_time`, `@cache_result`, сохранение метаданных |
| Класс-анализатор (`test_analyzers.py`) | 7 | `__len__`, `__str__`, `__iter__`, `__call__`, история, инкапсуляция, `from_json`, `from_csv`, `from_file`, расчёт метрик |
| Конвейер (`test_pipeline.py`) | 3 | последовательное применение, итерация, `len`/`str`, `build_operations` с `--verbose` |
| Граничные случаи и CLI (`test_edge_cases.py`) | 6 | пустой ввод и пустые файлы, защита от деления на ноль (`average_expense` при 0 расходов), несуществующий файл, директория, битый JSON/CSV, режим дозаписи `app.log`, коды выхода CLI `0/1/3` |

---

## 5. Результаты профилирования

### 5.1. Профилирование через `cProfile`

Команда запуска:
```bash
python -m cProfile -s cumulative main.py -i data/transactions.json --mode process --category продукты
```

Топ-5 функций по накопленному времени (`cumtime`, всего 41 951 вызовов за 0.122 сек):

| Функция | Вызовов | Общее время (сек) |
|---|:---:|:---:|
| `{built-in method builtins.exec}` | 47/1 | 0.122 |
| `main.py:1(<module>)` | 1 | 0.122 |
| `importlib._bootstrap:_find_and_load` | 57/6 | 0.106 |
| `main.py:101(main)` | 1 | 0.038 |
| `{built-in method _io.open_code}` | 40 | 0.030 |

При профилировании самой функции `main()` без учёта начального импорта модулей (9 747 вызовов за 0.037 сек) основное время занимает инициализация парсера `argparse` (`parse_args`: 0.024 сек), а чтение, фильтрация и сохранение 12 транзакций выполняются за ~0.013 сек.

### 5.2. Профилирование через `timeit`

Замеры выполнены на наборе `data/transactions.json` (12 транзакций, 1 000 итераций):

| Функция | 1000 вызовов (сек) | Один вызов (мс) |
|---|:---:|:---:|
| `create_category_filter("продукты")` | 0.001873 | 0.0019 |
| `create_amount_filter(2000.0)` | 0.000966 | 0.0010 |
| `create_date_range_filter("2026-11-01", "2026-11-30")` | 0.001484 | 0.0015 |
| `FinancePipeline` (3 фильтра подряд) | 0.007265 | 0.0073 |

### 5.3. Сравнение режимов работы

| Режим | Всего вызовов (`cProfile`) | Время выполнения (сек) |
|---|:---:|:---:|
| `process` | 41 951 | 0.122 |
| `analyze` | 41 954 | 0.115 |
| `stats` | 41 877 | 0.095 |

Режим `stats` работает быстрее остальных, поскольку не выполняет сериализацию и запись выходного файла `data/output.json`.

### 5.4. Узкое место и рекомендация по оптимизации

**Найденное узкое место:** при увеличении объёма данных и многократных запросах фильтрации по категориям функция `filter_by_category` (создаваемая фабрикой `create_category_filter`) каждый раз выполняет полный линейный проход $O(N)$ по всему списку транзакций с нормализацией строк `.strip().lower()`. Кроме того, конвейер `FinancePipeline` при наличии нескольких фильтров создаёт промежуточные списки на каждом этапе.

**Реализованная оптимизация и замер эффекта:** в класс `FinanceTracker` добавлен метод `index_by_category()`, который однократно строит хэш-индекс `{категория: [транзакции]}` для последующего поиска за $O(1)$. Проверка через `timeit` на массиве из **5 040 транзакций** (100 повторных выборок категории `"продукты"`):

| Подход | 100 запросов (сек) | 1 запрос (мс) | Ускорение |
|---|:---:|:---:|:---:|
| Линейный `filter_by_category` ($O(N)$) | 0.082220 | 0.8222 | 1.0x |
| Предварительный индекс `index_by_category()` ($O(1)$) | 0.000007 | 0.0001 | > 11 000x |

*Дополнительное наблюдение:* наивное кэширование `@cache_result` с JSON-сериализацией большого списка (5 040 словарей) в качестве ключа заняло 0.437 сек на 100 вызовов — медленнее линейного сканирования. Поэтому для больших коллекций рекомендуется именно предварительное индексирование (`index_by_category()`), а декоратор `@cache_result` целесообразно применять для вычислительно тяжёлых функций с компактными аргументами. Также при работе с файлами десятков мегабайт можно перевести конвейер на ленивые генераторы (`yield`) и библиотеку `orjson`.

---

## 6. Выводы

### 6.1. Что удалось

- Спроектирована и реализована модульная консольная утилита `finance-cli` для предметной области «Трекер личных финансов» с чистым разделением ответственности (`factories`, `decorators`, `analyzers`, `pipeline`, `logger`, `main`).
- Реализованы 5 фабрик-замыканий, 5 декораторов (включая два новых — `@measure_time` и `@cache_result`), 3 альтернативных конструктора через `@classmethod` (`from_json`, `from_csv`, `from_file`) и полный набор магических методов (`__len__`, `__str__`, `__call__`, `__iter__`).
- Настроено двунаправленное логирование (консоль + `data/app.log` в режиме дозаписи `"a"`) без единого вызова `print()` внутри пакета `src/`.
- Написано 42 модульных теста на `pytest`, все тесты пройдены, достигнуто покрытие кода **99%**.
- Выполнено профилирование через `cProfile` и `timeit`, найдено узкое место и подтверждён эффект оптимизации через индексирование категорий.

### 6.2. Что не удалось / возникшие трудности

- При тестировании кэширующего декоратора `@cache_result` на списке словарей возникла проблема нехэшируемости `list[dict]`; она была решена сериализацией ключа через `json.dumps(..., sort_keys=True)`, но профилирование показало накладные расходы при больших списках, что привело к добавлению `index_by_category()`.
- При автоматическом определении формата входного файла в `from_file()` пришлось вынести проверку существования пути (`_validate_input_path`) до проверки расширения, чтобы передача директории (например, `data/`) корректно завершалась кодом выхода `1`, а не ошибкой формата (`3`).

### 6.3. Что можно улучшить в будущем

- Добавить поддержку экспорта результатов не только в JSON, но и в CSV/Markdown-таблицы.
- Реализовать ротацию логов через `logging.handlers.RotatingFileHandler`.
- Добавить поддержку нескольких валют и автоматическую конвертацию по курсам ЦБ через внешний API.
- Настроить CI/CD через GitHub Actions и упаковать проект через `pyproject.toml` для установки через `pip`.

---

## Приложение А. Примеры запуска

```bash
python main.py --help
python main.py -i data/transactions.json -o data/output.json --mode process --category продукты
python main.py -i data/transactions.json --mode analyze --min-amount 2000
python main.py -i data/transactions.json --mode stats --start 2026-11-01 --end 2026-11-30
python main.py -i data/transactions.csv --mode process --type expense --start 2026-11-01 --end 2026-11-30 -v
```

## Приложение Б. Пример содержимого `data/app.log`

```text
[2026-12-12 22:55:18] [INFO] Запуск finance-cli v1.0.0 с аргументами: {'input': 'data/transactions.json', 'output': 'data/output.json', 'mode': 'process', 'verbose': False, 'category': 'продукты', 'min_amount': None, 'start': None, 'end': None, 'tx_type': None}
[2026-12-12 22:55:18] [INFO] Загружен JSON-файл: data\transactions.json (12 транзакций)
[2026-12-12 22:55:18] [DEBUG] Собрано операций для конвейера: 1
[2026-12-12 22:55:18] [DEBUG] [1/1] filter_by_category: 12 -> 3 транзакций, баланс -10400.00 (verbose=False)
[2026-12-12 22:55:18] [INFO] Конвейер (1 операций) завершён: осталось 3 из 12 транзакций
[2026-12-12 22:55:18] [INFO] Результат сохранён в файл: data\output.json (3 транзакций)
[2026-12-12 22:55:18] [INFO] Работа успешно завершена (код 0)
[2026-12-12 22:55:19] [INFO] Запуск finance-cli v1.0.0 с аргументами: {'input': 'data/missing.json', 'output': 'data/output.json', 'mode': 'process', 'verbose': False, 'category': None, 'min_amount': None, 'start': None, 'end': None, 'tx_type': None}
[2026-12-12 22:55:19] [ERROR] Входной файл не найден: data\missing.json
```

