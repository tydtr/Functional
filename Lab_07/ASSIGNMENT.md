# Вимоги варіанта 2 та відповідність

- Предметна область: каталог товарів; поля name, category, price, rating, stock.
- Очищення назв, відбір наявних товарів, коефіцієнт ціни, рейтинг — `pipeline.py`.
- `pipeline` реалізовано через `reduce`; `partial` застосовано для налаштування map/filter/sort/top та коефіцієнта ціни.
- `load_products` через `singledispatch`: str, Path, відкритий файл, list; JSON і CSV.
- `Product` з `total_ordering`, `__eq__`, `__lt__`, `NotImplemented`; порядок: rating, price, name.
- Використано `itemgetter`, `attrgetter`, `methodcaller`.
- pytest-тести охоплюють функції, джерела даних, валідацію та порівняння.
