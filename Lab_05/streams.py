"""Лінивий потік простих чисел та допоміжні утиліти для потокової обробки."""

from __future__ import annotations

from collections import deque
from collections.abc import Iterable, Iterator
from itertools import accumulate, count, dropwhile, islice, takewhile
from typing import TypeVar

T = TypeVar("T")


def naturals(start: int = 1) -> Iterator[int]:
    """Нескінченний потік натуральних чисел start, start + 1, ..."""
    yield from count(start)


def take(n: int, source: Iterable[T]) -> list[T]:
    """Повертає перші n елементів ітератора (споживає рівно n елементів)."""
    if n < 0:
        raise ValueError("n не може бути від'ємним.")
    return list(islice(source, n))


def drop(n: int, source: Iterable[T]) -> Iterator[T]:
    """Ліниво пропускає перші n елементів і повертає ітератор на решту."""
    if n < 0:
        raise ValueError("n не може бути від'ємним.")
    iterator = iter(source)
    next(islice(iterator, n, n), None)
    return iterator


def sliding_window(source: Iterable[T], k: int) -> Iterator[tuple[T, ...]]:
    """Створює послідовні вікна розміру k без матеріалізації всього потоку."""
    if k <= 0:
        raise ValueError("Розмір вікна k має бути додатним.")
    iterator = iter(source)
    window: deque[T] = deque(maxlen=k)
    for _ in range(k):
        try:
            window.append(next(iterator))
        except StopIteration:
            return
    yield tuple(window)
    for value in iterator:
        window.append(value)
        yield tuple(window)


def _has_no_divisor(n: int, found: list[int]) -> bool:
    """Перевіряє, що n не ділиться на жодне знайдене просте p з p * p <= n."""
    return all(n % p for p in takewhile(lambda p: p * p <= n, found))


def primes_from(source: Iterable[int]) -> Iterator[int]:
    """Прості числа з потоку натуральних чисел методом пробного ділення.

    Знайдені прості зберігаються лише для перевірки наступних кандидатів:
    число n ділиться на прості p, доки p * p <= n (їх перебирає takewhile).
    Потік-джерело споживається ліниво: по одному числу на кожного кандидата.
    """
    found: list[int] = []
    for n in source:
        if n < 2:
            continue
        if _has_no_divisor(n, found):
            found.append(n)
            yield n


def prime_stream() -> Iterator[int]:
    """Нескінченний потік простих чисел: інкрементальне решето Ератосфена.

    Словник composites відображає найближче складене число на прості, які його
    «викреслюють». Фіксованої верхньої межі та великого списку наперед немає.
    """
    composites: dict[int, list[int]] = {}
    for n in naturals(2):
        factors = composites.pop(n, None)
        if factors is None:
            composites[n * n] = [n]
            yield n
        else:
            for p in factors:
                composites.setdefault(n + p, []).append(p)


def first_primes(n: int) -> list[int]:
    """Повертає перші n простих чисел."""
    return take(n, prime_stream())


def nth_prime(n: int) -> int:
    """Повертає n-те просте число (нумерація з 1) без списку проміжних значень."""
    if n < 1:
        raise ValueError("n має бути додатним.")
    return next(drop(n - 1, prime_stream()))


def primes_below(limit: int) -> Iterator[int]:
    """Ліниво повертає прості числа, менші за limit."""
    yield from takewhile(lambda p: p < limit, prime_stream())


def primes_from_value(start: int) -> Iterator[int]:
    """Ліниво повертає прості числа, не менші за start."""
    yield from dropwhile(lambda p: p < start, prime_stream())


def prime_windows(k: int) -> Iterator[tuple[int, ...]]:
    """Вікна з k сусідніх простих чисел."""
    return sliding_window(prime_stream(), k)


def prime_gaps() -> Iterator[int]:
    """Різниці між сусідніми простими: 1, 2, 2, 4, 2, 4, ..."""
    for a, b in sliding_window(prime_stream(), 2):
        yield b - a


def twin_primes() -> Iterator[tuple[int, int]]:
    """Пари простих-близнюків (p, p + 2)."""
    for a, b in sliding_window(prime_stream(), 2):
        if b - a == 2:
            yield a, b


def prime_prefix_sums() -> Iterator[int]:
    """Префіксні суми простих чисел на основі itertools.accumulate."""
    return accumulate(prime_stream())


def window_sums(source: Iterable[int], k: int) -> Iterator[int]:
    """Суми по вікнах розміру k."""
    for window in sliding_window(source, k):
        yield sum(window)
