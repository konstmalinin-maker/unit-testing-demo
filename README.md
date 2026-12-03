# Unit Testing & Coverage Demo

[![CI Pipeline](https://github.com/konstmalinin-maker/unit-testing-demo/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/konstmalinin-maker/unit-testing-demo/actions/workflows/ci.yml)

Практическая работа №13 по программной инженерии. Python 3.10+; модуль
рассчитывает скидку и стоимость доставки. Локальные доказательства:
[локальные результаты](evidence/).

## Запуск

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest tests/ -v
python -m pytest --cov=app --cov-report=term-missing --cov-report=html --cov-fail-under=80 tests/
python -m app.discounts
```

В Windows вместо `source` используйте `\.venv\Scripts\Activate.ps1`
(относительный путь `.\.venv\Scripts\Activate.ps1`). Откройте `htmlcov/index.html`
после выполнения pytest. Артефакт **coverage-report** содержит HTML и JSON.

Скидка без признака VIP: 0/5/10/15% при порогах 1 000, 5 000 и 10 000.
VIP добавляет 5 процентных пунктов, итог ограничен 20%. Отрицательная сумма
считается ошибкой.

| Вес, кг | Базовая стоимость, ₽ |
|---|---:|
| 0 < вес < 5 | 100 |
| 5 ≤ вес ≤ 20 | 250 |
| вес > 20 | 500 |

Надбавка за регион: `local` 0 ₽; `country` 80 ₽; `international` 250 ₽.
За экспресс: 150 ₽. Положительность веса и известность региона проверяются.

## Мутационное тестирование (Linux/WSL)

```bash
python -m pip install -r requirements-mutation.txt
mutmut run --max-children 2
mutmut results --all true
```

Для повторной фиксации локальных скриншотов:
`python -m pip install playwright`; `python -m playwright install chromium --only-shell`;
`mutmut run --max-children 2 > mutmut-run.log 2>&1`;
`python scripts/capture_evidence.py`. При использовании системного Chromium
передайте его путь в `CHROMIUM_BIN`.

## Проверка, что порог блокирует CI

1. `pr13-ci-101` содержит буквальную пробу из методички. При закреплённой версии
   pytest-cov 4.1.0 включается проверка аргумента, поэтому число 101 отклоняется
   до прогона тестов.
2. `pr13-ci-red` использует допустимый порог 100% и один проходящий дымовой
   тест: реальное покрытие 33,33%, сам тест проходит, но команда возвращает 1.
3. `pr13-ci-green` и основная ветка возвращают порог 80% и запускают весь набор
   тестов. Отчёт загружается и при неуспешном пороге, поскольку последующие
   шаги используют `if: always()`.

Каждую демонстрацию надо опубликовать **отдельным push**, ожидая появления
запуска Actions перед следующим push; один push нескольких коммитов
создаёт проверку вершины, а не каждого исторического коммита.
