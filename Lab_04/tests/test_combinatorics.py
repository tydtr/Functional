"""Тести факторіала та біноміальних коефіцієнтів."""

import math
import sys

import pytest

from algorithms import (
    binomial_cache_clear,
    binomial_cache_info,
    binomial_iterative,
    binomial_memoized,
    binomial_recursive,
    factorial_iterative,
    factorial_recursive,
    factorial_tail,
)

BINOMIALS = (binomial_recursive, binomial_memoized, binomial_iterative)


@pytest.fixture(autouse=True)
def fresh_cache():
    binomial_cache_clear()
    yield
    binomial_cache_clear()


@pytest.mark.parametrize(
    "n, expected",
    [(0, 1), (1, 1), (2, 2), (5, 120), (10, 3628800), (20, 2432902008176640000)],
)
def test_factorial_values(n, expected):
    assert factorial_recursive(n) == expected
    assert factorial_iterative(n) == expected
    assert factorial_tail(n) == expected


def test_factorial_matches_math_module():
    for n in range(0, 60):
        assert factorial_recursive(n) == math.factorial(n)
        assert factorial_iterative(n) == math.factorial(n)


@pytest.mark.parametrize(
    "n, k, expected",
    [
        (0, 0, 1),
        (5, 0, 1),
        (5, 5, 1),
        (5, 1, 5),
        (5, 2, 10),
        (6, 3, 20),
        (10, 5, 252),
        (5, 6, 0),
        (0, 3, 0),
    ],
)
def test_binomial_values_and_edges(n, k, expected):
    for func in BINOMIALS:
        assert func(n, k) == expected


def test_binomial_matches_math_comb():
    for n in range(0, 16):
        for k in range(0, n + 2):
            expected = math.comb(n, k)
            assert binomial_recursive(n, k) == expected
            assert binomial_memoized(n, k) == expected
            assert binomial_iterative(n, k) == expected


def test_binomial_through_factorials():
    n, k = 12, 5
    by_factorials = factorial_iterative(n) // (
        factorial_iterative(k) * factorial_iterative(n - k)
    )
    assert binomial_memoized(n, k) == by_factorials


def test_binomial_properties():
    n = 14
    assert all(
        binomial_memoized(n, k) == binomial_memoized(n, n - k) for k in range(n + 1)
    )
    assert sum(binomial_memoized(n, k) for k in range(n + 1)) == 2**n
    for k in range(1, n):
        assert binomial_memoized(n, k) == binomial_memoized(
            n - 1, k - 1
        ) + binomial_memoized(n - 1, k)


def test_memoization_records_cache_hits():
    assert binomial_memoized(10, 5) == 252
    info = binomial_cache_info()
    assert info.misses > 0
    assert info.hits > 0
    assert info.currsize == info.misses


def test_cache_clear_resets_statistics():
    binomial_memoized(8, 4)
    binomial_cache_clear()
    info = binomial_cache_info()
    assert info.currsize == 0
    assert info.hits == 0
    assert info.misses == 0


def test_second_call_is_served_from_cache():
    binomial_memoized(12, 6)
    misses = binomial_cache_info().misses
    binomial_memoized(12, 6)
    assert binomial_cache_info().misses == misses


@pytest.mark.parametrize("value", [-1, 1.5, True, "5", None])
def test_invalid_n(value):
    with pytest.raises((TypeError, ValueError)):
        factorial_recursive(value)
    with pytest.raises((TypeError, ValueError)):
        factorial_iterative(value)
    with pytest.raises((TypeError, ValueError)):
        binomial_iterative(value, 1)


@pytest.mark.parametrize("n, k", [(5, -1), (5, 1.5), (5, True)])
def test_invalid_k(n, k):
    for func in BINOMIALS:
        with pytest.raises((TypeError, ValueError)):
            func(n, k)


def test_deep_recursion_fails_but_iteration_works():
    depth = sys.getrecursionlimit() * 3
    with pytest.raises(RecursionError):
        factorial_recursive(depth)
    with pytest.raises(RecursionError):
        factorial_tail(depth)  # tail-call, але TCO в CPython немає
    assert factorial_iterative(depth) == math.factorial(depth)
    assert binomial_iterative(depth, 2) == math.comb(depth, 2)
