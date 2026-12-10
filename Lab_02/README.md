# Лабораторна робота №2 — варіант 2

**Тема:** Функції вищого порядку, lambda та композиція.  
**Предметна область:** успішність студентів.

## Призначення

Програма зчитує список студентів із JSON, відбирає записи з достатньою
кількістю оцінок, обчислює середній бал, додає бонус студентам заданої групи
та формує рейтинг Top-N. Початкові записи не змінюються: кожна трансформація
створює новий словник.

## Структура проєкту

```text
Lab_02/
├── main.py
├── core.py
├── app.py
├── README.md
├── ASSIGNMENT.md
├── requirements.txt
├── pyproject.toml
├── sample_data.json
├── tests/
│   └── test_core.py
└── report/
    └── lab2.pdf
```

## Встановлення та запуск (Windows PowerShell)

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Запуск програми:

```powershell
python main.py --data sample_data.json --top 3
```

Приклад із власними параметрами:

```powershell
python main.py --data sample_data.json --top 4 --min-scores 3 --bonus-group "ІПЗ-22" --bonus 7
```

## Параметри

| Параметр | Призначення | Значення за замовчуванням |
|---|---|---:|
| `--data` | Шлях до JSON-файлу | `sample_data.json` |
| `--top` | Кількість студентів у рейтингу | `5` |
| `--min-scores` | Мінімальна кількість оцінок | `3` |
| `--bonus-group` | Група, якій нараховується бонус | `ІПЗ-21` |
| `--bonus` | Бонус до середнього бала | `5` |

## Логіка обчислень

1. `normalize_names()` нормалізує відображення імен.
2. `filter_by_min_scores()` залишає студентів із достатньою кількістю оцінок.
3. `with_score_statistics()` обчислює суму та середній бал.
4. `apply_group_bonus()` додає бонус студентам вибраної групи. Фінальний бал
   обмежується значенням 100.
5. `sort_and_take()` сортує за фінальним балом за спаданням, а при однаковому
   результаті — за `id` за зростанням, після чого бере Top-N.
6. `reduce_stats()` обчислює `count`, `sum_avg` та середній фінальний бал
   окремо для кожної групи (`group_avg`).

## Перевірки якості

```powershell
pytest -q
black --check .
ruff check .
mypy core.py app.py main.py tests
```
