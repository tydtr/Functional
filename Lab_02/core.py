"""Чисті функції функціонального конвеєра успішності студентів."""

from __future__ import annotations

from functools import reduce
from itertools import islice
from typing import Any, Callable, Iterable, Iterator, TypedDict, cast

from typing_extensions import NotRequired


class Student(TypedDict):
    id: int
    name: str
    group: str
    scores: list[float]
    total_score: NotRequired[float]
    avg_score: NotRequired[float]
    final_score: NotRequired[float]


class Stats(TypedDict):
    count: float
    sum_avg: float
    group_avg: dict[str, float]


class _Accumulator(TypedDict):
    count: float
    sum_avg: float
    group_sums: dict[str, float]
    group_counts: dict[str, float]


Transform = Callable[[Iterable[Student]], Iterable[Student]]


def compose(*functions: Callable[[Any], Any]) -> Callable[[Any], Any]:
    """Композиція функцій справа наліво."""

    def composed(value: Any) -> Any:
        result = value
        for function in reversed(functions):
            result = function(result)
        return result

    return composed


def filter_by_min_scores(min_scores: int = 3) -> Transform:
    """Залишає студентів, які мають достатню кількість оцінок."""
    return lambda students: (
        student for student in students if len(student["scores"]) >= min_scores
    )


def normalize_names() -> Transform:
    """Нормалізує імена, не змінюючи вхідні записи."""
    return lambda students: (
        {**student, "name": student["name"].strip().title()} for student in students
    )


def with_score_statistics() -> Transform:
    """Додає суму та середній бал за наявними оцінками."""

    def transform(students: Iterable[Student]) -> Iterator[Student]:
        for student in students:
            scores = student["scores"]
            total = float(sum(scores))
            average = total / len(scores) if scores else 0.0
            yield {
                **student,
                "total_score": total,
                "avg_score": average,
                "final_score": average,
            }

    return transform


def apply_group_bonus(group: str, bonus: float) -> Transform:
    """Додає бонус середньому балу студентів вибраної групи."""

    def transform(students: Iterable[Student]) -> Iterator[Student]:
        for student in students:
            current = float(student.get("avg_score", 0.0))
            final = (
                min(100.0, current + bonus) if student["group"] == group else current
            )
            yield {**student, "final_score": final}

    return transform


def sort_and_take(top_n: int) -> Callable[[Iterable[Student]], list[Student]]:
    """Сортує за фінальним балом, ID використовує як тай-брейкер."""

    def transform(students: Iterable[Student]) -> list[Student]:
        ordered = sorted(
            students,
            key=lambda student: (
                -float(student.get("final_score", 0.0)),
                student["id"],
            ),
        )
        return list(islice(ordered, max(0, top_n)))

    return transform


def build_pipeline(
    top_n: int = 5,
    min_scores: int = 3,
    bonus_group: str = "ІПЗ-21",
    bonus: float = 5.0,
) -> Callable[[Iterable[Student]], list[Student]]:
    """Створює конвеєр обробки успішності студентів."""
    pipeline = compose(
        sort_and_take(top_n),
        apply_group_bonus(bonus_group, bonus),
        with_score_statistics(),
        filter_by_min_scores(min_scores),
        normalize_names(),
    )
    return cast(Callable[[Iterable[Student]], list[Student]], pipeline)


def reduce_stats(students: Iterable[Student]) -> Stats:
    """Обчислює count, суму середніх балів і середній бал за групами."""
    initial: _Accumulator = {
        "count": 0.0,
        "sum_avg": 0.0,
        "group_sums": {},
        "group_counts": {},
    }

    def accumulate(acc: _Accumulator, student: Student) -> _Accumulator:
        group = student["group"]
        group_sums = {
            **acc["group_sums"],
            group: acc["group_sums"].get(group, 0.0)
            + float(student.get("final_score", student.get("avg_score", 0.0))),
        }
        group_counts = {
            **acc["group_counts"],
            group: acc["group_counts"].get(group, 0.0) + 1.0,
        }
        return {
            "count": acc["count"] + 1.0,
            "sum_avg": acc["sum_avg"] + float(student.get("avg_score", 0.0)),
            "group_sums": group_sums,
            "group_counts": group_counts,
        }

    accumulated = reduce(lambda acc, student: accumulate(acc, student), students, initial)
    group_avg = {
        group: total / accumulated["group_counts"][group]
        for group, total in accumulated["group_sums"].items()
    }
    return {
        "count": accumulated["count"],
        "sum_avg": accumulated["sum_avg"],
        "group_avg": group_avg,
    }
