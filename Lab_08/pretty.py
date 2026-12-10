"""Текстове представлення логічних виразів."""

from __future__ import annotations

from typing import assert_never

from model import And, Bool, Expr, Not, Or


def render(expr: Expr) -> str:
    """Повертає повністю дужковий запис виразу."""
    match expr:
        case Bool(value=value):
            return "True" if value else "False"
        case And(left=left, right=right):
            return f"({render(left)} AND {render(right)})"
        case Or(left=left, right=right):
            return f"({render(left)} OR {render(right)})"
        case Not(operand=operand):
            return f"(NOT {render(operand)})"
    assert_never(expr)
