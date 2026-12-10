"""Командний інтерфейс для демонстрації лабораторної роботи."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import cast

from core import Student, build_pipeline, reduce_stats


def load_students(path: Path) -> list[Student]:
    """Зчитує записи студентів із JSON-файлу."""
    with path.open("r", encoding="utf-8") as source:
        data = json.load(source)

    if not isinstance(data, list):
        raise ValueError("JSON повинен містити список студентів.")

    students: list[Student] = []
    for item in data:
        if not isinstance(item, dict):
            raise ValueError("Кожен запис має бути JSON-об'єктом.")
        required = {"id", "name", "group", "scores"}
        if not required.issubset(item):
            raise ValueError(f"У записі відсутні поля: {required - set(item)}")
        if not isinstance(item["scores"], list):
            raise ValueError("Поле scores повинно бути списком.")
        students.append(cast(Student, item))
    return students


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Аналіз успішності студентів."
    )
    parser.add_argument("--data", type=Path, default=Path("sample_data.json"))
    parser.add_argument(
        "--top", type=int, default=5, help="Кількість студентів у рейтингу"
    )
    parser.add_argument(
        "--min-scores", type=int, default=3,
        help="Мінімальна кількість оцінок для участі в рейтингу",
    )
    parser.add_argument("--bonus-group", default="ІПЗ-21")
    parser.add_argument("--bonus", type=float, default=5.0)
    args = parser.parse_args()

    students = load_students(args.data)
    pipeline = build_pipeline(
        top_n=args.top,
        min_scores=args.min_scores,
        bonus_group=args.bonus_group,
        bonus=args.bonus,
    )
    result = pipeline(students)

    print("\nРЕЙТИНГ УСПІШНОСТІ СТУДЕНТІВ")
    print("-" * 78)
    print(
        f"{'Місце':<7}{'ID':<6}{'Ім’я':<24}{'Група':<14}"
        f"{'Оцінок':>8}{'Середній':>10}{'З бонусом':>10}"
    )
    print("-" * 78)
    for place, student in enumerate(result, start=1):
        print(
            f"{place:<7}{student['id']:<6}{student['name']:<24}"
            f"{student['group']:<14}{len(student['scores']):>8}"
            f"{student['avg_score']:>10.2f}{student['final_score']:>10.2f}"
        )

    stats = reduce_stats(result)
    print("\nАГРЕГАЦІЯ ДЛЯ СФОРМОВАНОГО TOP-N")
    print(f"Кількість студентів: {int(stats['count'])}")
    print(f"Сума середніх балів: {stats['sum_avg']:.2f}")
    print("Середній бал за групами:")
    for group, average in sorted(stats["group_avg"].items()):
        print(f"  {group}: {average:.2f}")


if __name__ == "__main__":
    main()
