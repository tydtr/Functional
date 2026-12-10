from __future__ import annotations

import io
import json
from functools import partial
from operator import attrgetter, itemgetter, methodcaller
from pathlib import Path

import pytest

from loaders import load_products
from models import Product
from pipeline import (
    apply_price_factor,
    clean_and_rank,
    normalize_product,
    pipeline,
    sort_catalog,
    total_stock_value,
)

SAMPLE = [
    {
        "name": "  mouse ",
        "category": "accessories",
        "price": "25",
        "rating": "4.5",
        "stock": "10",
    },
    {
        "name": "keyboard",
        "category": "accessories",
        "price": "45",
        "rating": "4.8",
        "stock": "5",
    },
    {
        "name": "cable",
        "category": "accessories",
        "price": "5",
        "rating": "4.5",
        "stock": "0",
    },
    {
        "name": "monitor",
        "category": "electronics",
        "price": "300",
        "rating": "4.5",
        "stock": "2",
    },
]
CSV_TEXT = "name,category,price,rating,stock\nmouse,accessories,25,4.5,10\n"


def test_pipeline_uses_functions_in_order():
    assert pipeline(3, lambda x: x + 1, lambda x: x * 2, lambda x: x + 1) == 9


def test_pipeline_without_functions_returns_value():
    assert pipeline(7) == 7


def test_partial_price_factor():
    discount = partial(apply_price_factor, factor=0.5)
    row = normalize_product(SAMPLE[1])
    result = discount(row)
    assert result["final_price"] == 22.5
    assert "final_price" not in row


def test_load_json_string():
    assert load_products(json.dumps(SAMPLE)) == SAMPLE


def test_load_list_copies_records():
    loaded = load_products(SAMPLE)
    assert loaded == SAMPLE and loaded[0] is not SAMPLE[0]


def test_load_json_path(tmp_path: Path):
    path = tmp_path / "data.json"
    path.write_text(json.dumps(SAMPLE), encoding="utf-8")
    assert load_products(path) == SAMPLE
    assert load_products(str(path)) == SAMPLE


def test_load_csv_path(tmp_path: Path):
    path = tmp_path / "data.csv"
    path.write_text(CSV_TEXT, encoding="utf-8")
    assert load_products(path)[0]["name"] == "mouse"
    assert load_products(str(path))[0]["price"] == "25"


def test_load_open_json_file():
    assert load_products(io.StringIO(json.dumps(SAMPLE))) == SAMPLE


def test_load_open_csv_file():
    stream = io.StringIO(CSV_TEXT)
    stream.name = "data.csv"
    assert load_products(stream)[0]["stock"] == "10"


def test_unsupported_type():
    with pytest.raises(TypeError):
        load_products(42)


def test_normalize_product():
    normalized = normalize_product(SAMPLE[0])
    assert normalized["name"] == "Mouse"
    assert normalized["price"] == 25.0 and normalized["stock"] == 10


def test_clean_and_rank_filters_and_sorts():
    ranked = clean_and_rank(SAMPLE, top=3, price_factor=2)
    assert [row["name"] for row in ranked] == ["Keyboard", "Mouse", "Monitor"]
    assert ranked[0]["final_price"] == 90.0


def test_clean_and_rank_excludes_out_of_stock():
    names = [row["name"] for row in clean_and_rank(SAMPLE, top=10)]
    assert "Cable" not in names


def test_top_zero_and_negative():
    assert clean_and_rank(SAMPLE, top=0) == []
    with pytest.raises(ValueError):
        clean_and_rank(SAMPLE, top=-1)


def test_validation_errors():
    bad = {"name": "A", "category": "c", "price": 1, "rating": 6, "stock": 1}
    with pytest.raises(ValueError):
        normalize_product(bad)
    with pytest.raises(ValueError):
        normalize_product({"name": "A"})
    with pytest.raises(ValueError):
        load_products([1, 2])
    with pytest.raises(ValueError):
        apply_price_factor(normalize_product(SAMPLE[0]), factor=0)


def test_sort_catalog_multi_key():
    rows = [normalize_product(row) for row in SAMPLE]
    ordered = sort_catalog(rows)
    assert [row["name"] for row in ordered] == ["Keyboard", "Mouse", "Cable", "Monitor"]


def test_total_stock_value_with_reduce():
    rows = [normalize_product(row) for row in SAMPLE]
    assert total_stock_value(rows) == 25 * 10 + 45 * 5 + 300 * 2
    assert total_stock_value([]) == 0.0


def test_total_ordering_all_comparisons():
    low = Product("Cable", "Accessories", 5, 4.0, 1)
    middle = Product("Mouse", "Accessories", 25, 4.5, 1)
    high = Product("Keyboard", "Accessories", 45, 4.5, 1)
    assert high > middle and high >= middle
    assert middle < high and middle <= high
    assert middle != high and middle == Product(" mouse ", "accessories", 25, 4.5, 9)
    assert sorted([high, low, middle]) == [low, middle, high]


def test_total_ordering_other_type_returns_not_implemented():
    product = Product("A", "B", 1, 1, 1)
    assert product.__eq__(object()) is NotImplemented
    assert product.__lt__(object()) is NotImplemented
    assert product != 5


def test_operator_helpers():
    rows = [{"name": " Mouse ", "price": 25}, {"name": "Keyboard", "price": 45}]
    assert sorted(rows, key=itemgetter("price"), reverse=True)[0]["name"] == "Keyboard"
    assert methodcaller("title")(methodcaller("strip")("  mouse  ")) == "Mouse"
    objects = [Product("Mouse", "A", 25, 4.5, 1), Product("Keyboard", "A", 45, 4.8, 1)]
    assert attrgetter("price")(max(objects)) == 45
