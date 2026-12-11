# Delivery Service — рефакторинг легаси-сервиса (v1 → v2)

Прикладная область: **расчёт стоимости доставки** (стандарт / экспресс / хрупкое / груз),
коэффициенты городов и промокоды. Стек: Python 3.10+, Ruff, pytest, Git/GitHub.

* **v1** — первый коммит в `main`, сохранён в `legacy/delivery_v1.py`: монолит 120 строк.
* **v2** — пакет `delivery/` с тем же поведением, тестами и Quality Gate.

## Что было не так в v1 (7 из 7 проблем)

| # | Проблема | Где в v1 |
|---|----------|----------|
| 1 | God-функция | `process()` — 64 строки: чтение файла, валидация, расчёт, вывод, запись отчёта |
| 2 | Сложные ветвления | цепочки `if/elif` по типу доставки (4), городу (4), промокоду (3) |
| 3 | Магические числа | `500`, `12`, `8.5`, `1.15`, `300`, `0.9`, `1.25`, `1000`, `5000` … |
| 4 | Дублирование | блок расчёта скопирован в `quick_quote()` |
| 5 | Опасные конструкции | `log=[]`, голый `except:`, `open()` без `with` |
| 6 | Нет типизации / старый синтаксис | нет type hints, `%`-форматирование, неиспользуемые импорты `os`, `datetime` |
| 7 | Нулевая тестируемость | `input()`, `print()`, глобальные `TOTAL`, `ERRORS` |

## Архитектура v2

```
delivery/
├── models.py      # dataclass: Order, PricedOrder, BatchResult; OrderError
├── validation.py  # разбор и проверка строки CSV (границы вынесены в константы)
├── pricing.py     # паттерн Strategy (4 тарифа) + словари городов и промокодов
├── service.py     # DeliveryService: бизнес-логика без I/O
├── storage.py     # чтение CSV / запись JSON (через with)
└── cli.py         # единственное место с print() и argparse
```

* `if/elif` по типу доставки → **Strategy** (реестр `STRATEGIES`);
  по городу и промокоду → **диспетчеризация через словарь**.
* Магические числа → именованные константы.
* Изменяемый аргумент по умолчанию удалён; тест `test_no_state_leaks_between_calls` фиксирует баг.

## Запуск

```bash
pip install -e ".[dev]"
python -m delivery batch tests/orders_sample.csv --report report.json
python -m delivery quote --weight 10 --distance 100 --kind standard --city Almaty
pytest --cov=delivery
ruff check . && ruff format --check .
```

## Метрики «Было (v1) / Стало (v2)»

| Метрика | v1 | v2 |
|---------|----|----|
| Замечания Ruff (E,F,I,UP,B,SIM,C90) | **11** | **0** |
| Замечания Pylint | 18 | 1 |
| Макс. цикломатическая сложность (radon) | **21** (`process`, ранг D) | **5** (ранг A) |
| Средняя цикломатическая сложность | 12,5 (D/C) | 2,0 (A) |
| Модулей | 1 | 7 (+`__init__`) |
| Длиннейшая функция | 64 строки | ≈ 20 строк |
| Тесты pytest | 0 | 39 (покрытие 99 %) |

Воспроизведение: `ruff check --isolated --select E,F,I,UP,B,SIM,C90 legacy/delivery_v1.py --statistics`,
`radon cc -s legacy delivery`, `pylint legacy/delivery_v1.py delivery`.

## Намеренные отличия v2 от v1 (исправленные дефекты)

* пустая строка в CSV больше не роняет программу (в v1 — `IndexError` вне `try`);
* `nan`/`inf` в весе и расстоянии отвергаются;
* ошибки уходят в `stderr`, а не в `stdout`;
* добавлено поле `errors` в `report.json`.
Расчётные цены совпадают с v1 (регрессионный тест `test_regression_matches_v1_behaviour`).

## Quality Gate

```bash
./scripts/install_hooks.sh      # ставит .git/hooks/pre-commit
```
Хук запускает `ruff check`, `ruff format --check`, `pytest` и **блокирует коммит** при любой ошибке.
Те же шаги выполняются в GitHub Actions (`.github/workflows/ci.yml`) на каждый Pull Request.

Демонстрация блокировки (для защиты):
```bash
printf 'import os\nx=1\n' > dirty.py && git add dirty.py && git commit -m "dirty"   # ❌ заблокирован
```

## Git-процесс

| Issue | Ветка | Pull Request |
|-------|-------|--------------|
| #1 Настроить Ruff, pre-commit, CI | `chore/1-ruff-precommit` | PR #1 |
| #2 Устранить God-модуль и дублирование (Strategy) | `refactor/2-decompose-god-module` | PR #2 |
| #3 Покрыть логику тестами | `test/3-pytest-coverage` | PR #3 |
| #4 README и таблица метрик | `docs/4-readme-metrics` | PR #4 |

Тексты Issues и команды для их создания — в `docs/ISSUES.md`.

> Playwright: сервис консольный, не веб, поэтому E2E-тесты Playwright (требуются только «для веб-сервисов») не применимы.
