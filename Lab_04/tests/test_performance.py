"""Невеликий benchmark для порівняння реалізацій."""

from algorithms import (
    binomial_cache_clear,
    binomial_iterative,
    binomial_memoized,
    binomial_recursive,
    factorial_iterative,
    factorial_recursive,
)
from main import BINOMIAL_K, BINOMIAL_N, FACTORIAL_N, run_benchmark


def test_performance_comparison():
    results = run_benchmark()
    binomial = results["binomial"]
    factorial = results["factorial"]

    binomial_cache_clear()
    expected = binomial_iterative(BINOMIAL_N, BINOMIAL_K)
    assert binomial_recursive(BINOMIAL_N, BINOMIAL_K) == expected
    assert binomial_memoized(BINOMIAL_N, BINOMIAL_K) == expected
    assert factorial_recursive(FACTORIAL_N) == factorial_iterative(FACTORIAL_N)

    assert binomial["memoized"] > 0
    assert binomial["iterative"] > 0
    assert factorial["recursive"] > 0
    assert factorial["iterative"] > 0
    # експоненційна наївна рекурсія має бути суттєво повільнішою за кеш
    assert binomial["naive"] > binomial["memoized"]
