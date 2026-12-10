"""Консольна демонстрація: факторіал і біноміальні коефіцієнти (варіант 2)."""

from __future__ import annotations

import json
import sys
from collections.abc import Callable
from pathlib import Path
from timeit import timeit

from algorithms import (
    binomial_cache_clear,
    binomial_cache_info,
    binomial_iterative,
    binomial_memoized,
    binomial_recursive,
    factorial_iterative,
    factorial_recursive,
)

BENCHMARK_FILE = Path(__file__).with_name("benchmark_results.json")
BINOMIAL_N, BINOMIAL_K, BINOMIAL_RUNS = 24, 12, 3
FACTORIAL_N, FACTORIAL_RUNS = 900, 1000


def run_benchmark() -> dict[str, dict[str, float]]:
    """Вимірює час (сумарний для заданої кількості запусків) усіх версій."""

    def cold_memoized() -> int:
        binomial_cache_clear()  # кожен запуск стартує з порожнім кешем
        return binomial_memoized(BINOMIAL_N, BINOMIAL_K)

    binomial = {
        "n": float(BINOMIAL_N),
        "k": float(BINOMIAL_K),
        "runs": float(BINOMIAL_RUNS),
        "naive": timeit(
            lambda: binomial_recursive(BINOMIAL_N, BINOMIAL_K),
            number=BINOMIAL_RUNS,
        ),
        "memoized": timeit(cold_memoized, number=BINOMIAL_RUNS),
        "iterative": timeit(
            lambda: binomial_iterative(BINOMIAL_N, BINOMIAL_K),
            number=BINOMIAL_RUNS,
        ),
    }
    factorial = {
        "n": float(FACTORIAL_N),
        "runs": float(FACTORIAL_RUNS),
        "recursive": timeit(
            lambda: factorial_recursive(FACTORIAL_N), number=FACTORIAL_RUNS
        ),
        "iterative": timeit(
            lambda: factorial_iterative(FACTORIAL_N), number=FACTORIAL_RUNS
        ),
    }
    return {"binomial": binomial, "factorial": factorial}


def read_int(prompt: str) -> int | None:
    """Зчитує ціле число; для некоректного вводу повертає None."""
    text = input(prompt).strip()
    try:
        return int(text)
    except ValueError:
        print("Потрібно ввести ціле число.")
        return None


def ask_nk() -> tuple[int, int] | None:
    n = read_int("n = ")
    k = read_int("k = ")
    if n is None or k is None:
        return None
    return n, k


def call_safely(func: Callable[..., int], label: str, *args: int) -> None:
    """Виконує обчислення та показує зрозуміле повідомлення про помилку."""
    try:
        print(f"{label} = {func(*args)}")
    except (TypeError, ValueError) as error:
        print(f"Помилка вхідних даних: {error}")
    except RecursionError:
        print("RecursionError: перевищено ліміт глибини рекурсії.")


def main() -> None:
    while True:
        print("\n=== Факторіал і біноміальні коефіцієнти — варіант 2 ===")
        print("1. Факторіал рекурсивно")
        print("2. Факторіал ітеративно")
        print("3. C(n,k) рекурсивно без кешу")
        print("4. C(n,k) рекурсивно з lru_cache")
        print("5. C(n,k) ітеративно")
        print("6. Показати статистику кешу")
        print("7. Очистити кеш")
        print("8. Порівняти час виконання")
        print("0. Вихід")
        choice = input("Ваш вибір: ").strip()

        if choice == "1":
            n = read_int("n = ")
            if n is not None:
                call_safely(factorial_recursive, f"{n}!", n)
        elif choice == "2":
            n = read_int("n = ")
            if n is not None:
                call_safely(factorial_iterative, f"{n}!", n)
        elif choice in {"3", "4", "5"}:
            pair = ask_nk()
            if pair is not None:
                a, b = pair
                funcs = {
                    "3": binomial_recursive,
                    "4": binomial_memoized,
                    "5": binomial_iterative,
                }
                func = funcs[choice]
                call_safely(func, f"C({a},{b})", a, b)
        elif choice == "6":
            print(f"Статистика кешу: {binomial_cache_info()}")
        elif choice == "7":
            binomial_cache_clear()
            print("Кеш очищено.")
        elif choice == "8":
            print(json.dumps(run_benchmark(), indent=2))
        elif choice == "0":
            print("Роботу завершено.")
            break
        else:
            print("Невідомий пункт меню. Спробуйте ще раз.")


if __name__ == "__main__":
    if "--benchmark" in sys.argv:
        BENCHMARK_FILE.write_text(
            json.dumps(run_benchmark(), indent=2) + "\n", encoding="utf-8"
        )
        print(f"Результати збережено у {BENCHMARK_FILE.name}")
    else:
        main()
