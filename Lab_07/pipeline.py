"""Функціональний конвеєр обробки каталогу товарів."""

from __future__ import annotations

from functools import partial, reduce
from operator import add, itemgetter, methodcaller
from typing import Any, Callable, Iterable, TypeVar

T = TypeVar("T")


def pipeline(value: T, *funcs: Callable[[Any], Any]) -> Any:
    """Послідовно передає результат кожної функції наступній."""
    return reduce(lambda current, func: func(current), funcs, value)


get_name = itemgetter("name")
get_category = itemgetter("category")
get_price = itemgetter("price")
get_rating = itemgetter("rating")
get_stock = itemgetter("stock")
strip_text = methodcaller("strip")
title_text = methodcaller("title")
split_words = methodcaller("split")


def clean_name(value: Any) -> str:
    """Прибирає зайві пробіли (в т.ч. всередині) та приводить до Title Case."""
    return str(title_text(" ".join(split_words(str(value)))))


def normalize_product(row: dict[str, Any]) -> dict[str, Any]:
    """Нормалізує типи та текст одного запису про товар."""
    required = {"name", "category", "price", "rating", "stock"}
    missing = required.difference(row)
    if missing:
        raise ValueError(f"У записі відсутні поля: {', '.join(sorted(missing))}")
    name = clean_name(get_name(row))
    if not name:
        raise ValueError("Назва товару не може бути порожньою")
    price = float(get_price(row))
    rating = float(get_rating(row))
    stock = int(float(get_stock(row)))
    if price < 0:
        raise ValueError("Ціна не може бути від'ємною")
    if not 0 <= rating <= 5:
        raise ValueError("Рейтинг має бути в діапазоні від 0 до 5")
    if stock < 0:
        raise ValueError("Залишок не може бути від'ємним")
    return {
        "name": name,
        "category": clean_name(get_category(row)),
        "price": price,
        "rating": rating,
        "stock": stock,
    }


def apply_price_factor(row: dict[str, Any], factor: float = 1.0) -> dict[str, Any]:
    """Додає final_price = price × factor (без мутації вхідного запису)."""
    if factor <= 0:
        raise ValueError("Коефіцієнт ціни має бути додатним")
    return {**row, "final_price": round(get_price(row) * factor, 2)}


def in_stock(row: dict[str, Any]) -> bool:
    """Товар наявний, якщо залишок на складі більший за нуль."""
    return bool(get_stock(row) > 0)


def map_with(function: Callable[[Any], Any]) -> Callable[[Iterable[Any]], map]:
    return partial(map, function)


def filter_with(predicate: Callable[[Any], bool]) -> Callable[[Iterable[Any]], filter]:
    return partial(filter, predicate)


def rank_key(row: dict[str, Any]) -> tuple[float, float, str]:
    """Ключ рейтингу: rating ↓, final_price ↑, name ↑."""
    return (-get_rating(row), row["final_price"], get_name(row).casefold())


def take_top(count: int, rows: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    if count < 0:
        raise ValueError("top не може бути від'ємним")
    return list(rows)[:count]


def sort_catalog(rows: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    """Сортує за (category ↑, price ↓, name ↑) стабільними проходами itemgetter."""
    by_name = sorted(rows, key=itemgetter("name"))
    by_price = sorted(by_name, key=itemgetter("price"), reverse=True)
    return sorted(by_price, key=itemgetter("category"))


def total_stock_value(rows: Iterable[dict[str, Any]]) -> float:
    """Сумарна вартість залишків, обчислена згорткою reduce."""
    values = map(lambda row: get_price(row) * get_stock(row), rows)
    return round(reduce(add, values, 0.0), 2)


def clean_and_rank(
    source: object, top: int = 3, price_factor: float = 1.0
) -> list[dict[str, Any]]:
    """Завантажує, нормалізує, відбирає наявні товари та повертає Top-N."""
    from loaders import load_products

    if top < 0:
        raise ValueError("top не може бути від'ємним")
    normalize_stage = map_with(normalize_product)
    stock_stage = filter_with(in_stock)
    price_stage = map_with(partial(apply_price_factor, factor=price_factor))
    sort_stage = partial(sorted, key=rank_key)
    top_stage = partial(take_top, top)
    ranked: list[dict[str, Any]] = pipeline(
        load_products(source),
        normalize_stage,
        stock_stage,
        price_stage,
        list,
        sort_stage,
        top_stage,
    )
    return ranked
