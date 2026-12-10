from __future__ import annotations

import dataclasses

import pytest

from evaluator import (
    Formula,
    apply_operator,
    depth,
    eval_expr,
    evaluate_all,
    node_count,
)
from model import And, Bool, Evaluable, Expr, Not, Or
from pretty import render

T = Bool(True)
F = Bool(False)


def test_bool() -> None:
    assert eval_expr(T) is True
    assert eval_expr(F) is False


@pytest.mark.parametrize(
    ("left", "right", "expected"),
    [(T, T, True), (T, F, False), (F, T, False), (F, F, False)],
)
def test_and_truth_table(left: Bool, right: Bool, expected: bool) -> None:
    assert eval_expr(And(left, right)) is expected


@pytest.mark.parametrize(
    ("left", "right", "expected"),
    [(T, T, True), (T, F, True), (F, T, True), (F, F, False)],
)
def test_or_truth_table(left: Bool, right: Bool, expected: bool) -> None:
    assert eval_expr(Or(left, right)) is expected


def test_not() -> None:
    assert eval_expr(Not(T)) is False
    assert eval_expr(Not(F)) is True
    assert eval_expr(Not(Not(T))) is True


def test_nested_expression() -> None:
    expr = And(Or(T, F), Not(And(F, T)))
    assert eval_expr(expr) is True
    assert eval_expr(Not(And(T, Or(F, T)))) is False


def test_de_morgan() -> None:
    for a in (T, F):
        for b in (T, F):
            assert eval_expr(Not(And(a, b))) == eval_expr(Or(Not(a), Not(b)))
            assert eval_expr(Not(Or(a, b))) == eval_expr(And(Not(a), Not(b)))


def test_deep_nesting() -> None:
    expr: Expr = T
    for _ in range(200):
        expr = Not(expr)
    assert eval_expr(expr) is True
    assert depth(expr) == 201 and node_count(expr) == 201


def test_apply_operator_literal() -> None:
    assert apply_operator("and", True, False) is False
    assert apply_operator("or", True, False) is True
    assert apply_operator("not", True) is False


def test_render() -> None:
    expr = And(Or(T, F), Not(F))
    assert render(expr) == "((True OR False) AND (NOT False))"
    assert render(Bool(False)) == "False"


def test_node_count_and_depth() -> None:
    expr = Not(And(T, Or(F, T)))
    assert node_count(expr) == 6
    assert depth(expr) == 4
    assert node_count(T) == 1 and depth(T) == 1


def test_nodes_are_immutable() -> None:
    node = Bool(True)
    with pytest.raises(dataclasses.FrozenInstanceError):
        node.value = False  # type: ignore[misc]


def test_evaluation_does_not_change_input() -> None:
    expr = And(Or(T, F), Not(F))
    before = render(expr)
    eval_expr(expr)
    assert render(expr) == before and expr == And(Or(T, F), Not(F))


def test_equality_and_hash() -> None:
    assert And(T, F) == And(T, F)
    other: object = Or(T, F)
    assert And(T, F) != other
    assert len({Not(T), Not(T)}) == 1


class AlwaysTrue:
    """Не наслідує Evaluable, але структурно йому відповідає."""

    def evaluate(self) -> bool:
        return True


def test_protocol_evaluable() -> None:
    items: list[Evaluable] = [Formula(And(T, F)), Formula(Not(F)), AlwaysTrue()]
    assert evaluate_all(items) == [False, True, True]
    assert evaluate_all([]) == []
