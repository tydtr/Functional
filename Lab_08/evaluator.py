"""Чисті функції обчислення та аналізу логічних виразів (match/case)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, assert_never

from model import And, Bool, Evaluable, Expr, LogicalOperator, Not, Or


def apply_operator(operator: LogicalOperator, left: bool, right: bool = False) -> bool:
    """Застосовує логічний оператор; для "not" другий аргумент ігнорується."""
    match operator:
        case "and":
            return left and right
        case "or":
            return left or right
        case "not":
            return not left
    assert_never(operator)


def eval_expr(expr: Expr) -> bool:
    """Обчислює логічний вираз рекурсивно, не змінюючи вузли."""
    match expr:
        case Bool(value=value):
            return value
        case And(left=left, right=right, operator=operator):
            return apply_operator(operator, eval_expr(left), eval_expr(right))
        case Or(left=left, right=right, operator=operator):
            return apply_operator(operator, eval_expr(left), eval_expr(right))
        case Not(operand=operand, operator=operator):
            return apply_operator(operator, eval_expr(operand))
    assert_never(expr)


def node_count(expr: Expr) -> int:
    """Кількість вузлів дерева виразу."""
    match expr:
        case Bool():
            return 1
        case And(left=left, right=right) | Or(left=left, right=right):
            return 1 + node_count(left) + node_count(right)
        case Not(operand=operand):
            return 1 + node_count(operand)
    assert_never(expr)


def depth(expr: Expr) -> int:
    """Глибина дерева виразу (листок має глибину 1)."""
    match expr:
        case Bool():
            return 1
        case And(left=left, right=right) | Or(left=left, right=right):
            return 1 + max(depth(left), depth(right))
        case Not(operand=operand):
            return 1 + depth(operand)
    assert_never(expr)


@dataclass(frozen=True)
class Formula:
    """Обгортка над виразом, що структурно відповідає Protocol Evaluable."""

    expr: Expr

    def evaluate(self) -> bool:
        return eval_expr(self.expr)


def evaluate_all(items: Iterable[Evaluable]) -> list[bool]:
    """Обчислює будь-які об'єкти, що підтримують Evaluable."""
    return [item.evaluate() for item in items]
