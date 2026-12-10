"""Micro-measurement comparing mutable and immutable catalog updates."""

from timeit import timeit

from baseline import MutableBook, mutable_add_genre, mutable_change_availability
from core import add_genre, change_availability, create_example_book


def test_measure_mutable_and_immutable_updates() -> None:
    iterations = 2000

    def mutable_operation() -> None:
        book = MutableBook(1, "Benchmark book")
        mutable_add_genre(book, "history")
        mutable_change_availability(book, False)

    template = create_example_book()

    def immutable_operation() -> None:
        book = add_genre(template, "history")
        change_availability(book, False)

    mutable_seconds = timeit(mutable_operation, number=iterations)
    immutable_seconds = timeit(immutable_operation, number=iterations)
    print(f"Mutable baseline: {mutable_seconds:.6f} s ({iterations} iterations)")
    print(f"Immutable model:  {immutable_seconds:.6f} s ({iterations} iterations)")
    print("Note: timings depend on hardware and Python version.")
    assert mutable_seconds > 0
    assert immutable_seconds > 0
