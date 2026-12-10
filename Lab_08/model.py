"""ADT логічних виразів: Bool, And, Or, Not."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, Protocol, TypeAlias, Union

LogicalOperator: TypeAlias = Literal["and", "or", "not"]


class Evaluable(Protocol):
    """Структурний контракт: будь-який об'єкт, що можна обчислити до bool."""

    def evaluate(self) -> bool: ...


@dataclass(frozen=True)
class Bool:
    value: bool


@dataclass(frozen=True)
class And:
    left: Expr
    right: Expr
    operator: Literal["and"] = "and"


@dataclass(frozen=True)
class Or:
    left: Expr
    right: Expr
    operator: Literal["or"] = "or"


@dataclass(frozen=True)
class Not:
    operand: Expr
    operator: Literal["not"] = "not"


Expr: TypeAlias = Union[Bool, And, Or, Not]
