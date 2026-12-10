"""Демонстраційний запуск лабораторної роботи №8, варіант 2."""

from __future__ import annotations

from evaluator import Formula, depth, eval_expr, evaluate_all, node_count
from model import And, Bool, Expr, Not, Or
from pretty import render


def main() -> None:
    expressions: list[Expr] = [
        And(Bool(True), Bool(False)),
        Or(Bool(False), Not(Bool(False))),
        Not(And(Bool(True), Or(Bool(False), Bool(True)))),
        And(Or(Bool(True), Bool(False)), Not(And(Bool(False), Bool(True)))),
    ]
    print("Логічні вирази:")
    for number, expr in enumerate(expressions, start=1):
        print(
            f"{number}. {render(expr)} = {eval_expr(expr)} "
            f"(вузлів: {node_count(expr)}, глибина: {depth(expr)})"
        )

    print("\nОбчислення через Protocol Evaluable:")
    print(evaluate_all(Formula(expr) for expr in expressions))


if __name__ == "__main__":
    main()
