# Лабораторна робота №7 — варіант 2

**Тема:** `functools` та `operator`. **Предметна область:** каталог товарів.

## Реалізація
- `pipeline(value, *funcs)` послідовно виконує функції за допомогою `functools.reduce`.
- `clean_and_rank(source, top=3, price_factor=1.0)` завантажує записи, нормалізує поля `name`, `category`, `price`, `rating`, `stock`, залишає лише наявні товари (`stock > 0`), застосовує коефіцієнт ціни та формує Top-N.
- Коефіцієнт ціни задається через `partial(apply_price_factor, factor=...)`: `final_price = price × factor`.
- Рейтинг товарів: `rating` ↓, `final_price` ↑, `name` ↑.
- `load_products` використовує `singledispatch` і підтримує JSON-рядок, шлях `str`, `Path`, відкритий текстовий файл та список словників; файлові джерела підтримують JSON і CSV.
- `Product` використовує `@total_ordering`; порядок порівняння визначається за `rating`, потім `price`, потім `name`.
- `sort_catalog` сортує за `(category, -price, name)` стабільними проходами з `itemgetter`.
- `total_stock_value` обчислює вартість залишків через `reduce`.
- Застосовано `partial`, `reduce`, `itemgetter`, `attrgetter` і `methodcaller`.

## Запуск
```bash
python -m pip install -r requirements.txt
python main.py
pytest -q
```

## Перевірки стилю та типів
```bash
black --check .
ruff check .
mypy .
```

## Структура
`loaders.py` — поліморфне завантаження; `pipeline.py` — конвеєр; `models.py` — модель порівняння; `main.py` — демонстрація; `tests/` — автоматичні тести; `report/` — звіт.
