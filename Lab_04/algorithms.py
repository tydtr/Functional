"""Рекурсивні та ітеративні алгоритми: факторіал і біноміальні коефіцієнти."""

from __future__ import annotations

from functools import cache
from typing import Protocol


class CacheStatistics(Protocol):
    """Поля статистики, які повертає functools.lru_cache."""

    @property
    def hits(self) -> int: ...

    @property
    def misses(self) -> int: ...

    @property
    def maxsize(self) -> int | None: ...

    @property
    def currsize(self) -> int: ...


def _validate(value: int, name: str) -> None:
    """Перевіряє, що значення є цілим невід'ємним числом (bool відхиляється)."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"Параметр {name} має бути цілим числом.")
    if value < 0:
        raise ValueError(f"Параметр {name} не може бути від'ємним.")


# ---------------------------------------------------------------- факторіал


def factorial_recursive(n: int) -> int:
    """Чистий рекурсивний факторіал: n! = n * (n - 1)!, база 0! = 1! = 1."""
    _validate(n, "n")

    def fact(m: int) -> int:
        if m <= 1:
            return 1
        return m * fact(m - 1)

    return fact(n)


def factorial_tail(n: int, acc: int = 1) -> int:
    """Псевдо-хвостова рекурсія: у CPython TCO немає, тому стек все одно росте."""
    _validate(n, "n")
    _validate(acc, "acc")
    if n <= 1:
        return acc
    return factorial_tail(n - 1, acc * n)


def factorial_iterative(n: int) -> int:
    """Ітеративний факторіал: не використовує стек викликів."""
    _validate(n, "n")
    result = 1
    for factor in range(2, n + 1):
        result *= factor
    return result


# ------------------------------------------------- біноміальні коефіцієнти


def binomial_recursive(n: int, k: int) -> int:
    """Наївна рекурсія за правилом Паскаля: C(n,k) = C(n-1,k-1) + C(n-1,k)."""
    _validate(n, "n")
    _validate(k, "k")
    if k > n:
        return 0

    def comb(a: int, b: int) -> int:
        if b == 0 or b == a:
            return 1
        return comb(a - 1, b - 1) + comb(a - 1, b)

    return comb(n, k)


@cache
def _binomial_cached(n: int, k: int) -> int:
    """Мемоізований крок правила Паскаля; ключ кешу — пара (n, k)."""
    if k == 0 or k == n:
        return 1
    return _binomial_cached(n - 1, k - 1) + _binomial_cached(n - 1, k)


def binomial_memoized(n: int, k: int) -> int:
    """C(n,k) за правилом Паскаля з кешуванням підзадач через lru_cache."""
    _validate(n, "n")
    _validate(k, "k")
    if k > n:
        return 0
    return _binomial_cached(n, k)


def binomial_cache_info() -> CacheStatistics:
    """Повертає статистику кешу functools.lru_cache."""
    return _binomial_cached.cache_info()


def binomial_cache_clear() -> None:
    """Очищає кеш мемоізованих станів."""
    _binomial_cached.cache_clear()


def binomial_iterative(n: int, k: int) -> int:
    """Ітеративне ДП: один рядок трикутника Паскаля, що оновлюється справа наліво."""
    _validate(n, "n")
    _validate(k, "k")
    if k > n:
        return 0
    row = [1] + [0] * k
    for i in range(1, n + 1):
        for j in range(min(i, k), 0, -1):
            row[j] += row[j - 1]
    return row[k]
