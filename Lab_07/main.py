"""Єдина точка входу для демонстрації лабораторної роботи №7, варіант 2."""

from __future__ import annotations

from operator import attrgetter
from pathlib import Path

from loaders import load_products
from models import Product
from pipeline import clean_and_rank, sort_catalog, total_stock_value

BASE = Path(__file__).parent


def main() -> None:
    json_path = BASE / "sample_data.json"
    csv_path = BASE / "sample_data.csv"
    print("Лабораторна робота №7 — варіант 2")
    print("Top-3 наявних товарів (ціни зі знижкою 10%):")
    for number, row in enumerate(
        clean_and_rank(json_path, top=3, price_factor=0.9), start=1
    ):
        print(
            f"{number}. {row['name']}: рейтинг {row['rating']}; "
            f"ціна {row['price']} → {row['final_price']}; на складі: {row['stock']}"
        )

    print("\nЗавантаження CSV через singledispatch:")
    csv_rows = load_products(csv_path)
    print(f"Кількість записів: {len(csv_rows)}")
    stock_value = total_stock_value(clean_and_rank(csv_path, top=100))
    print(f"Вартість залишків (reduce): {stock_value}")

    print("\nСортування за (category, -price, name) через itemgetter:")
    for row in sort_catalog(clean_and_rank(json_path, top=100)):
        print(f"{row['category']:<12} {row['price']:>9} {row['name']}")

    print("\nПорівняння об'єктів Product:")
    products = [
        Product("Mouse", "Accessories", 25, 4.5, 10),
        Product("Keyboard", "Accessories", 45, 4.8, 5),
        Product("Cable", "Accessories", 5, 4.5, 40),
    ]
    print(sorted(products, key=attrgetter("price")))
    print(f"Найвищий порядок: {max(products)}")


if __name__ == "__main__":
    main()
