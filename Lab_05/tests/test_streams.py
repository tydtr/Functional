import inspect
from itertools import count, islice

import pytest

from streams import (
    drop,
    first_primes,
    naturals,
    nth_prime,
    prime_gaps,
    prime_prefix_sums,
    prime_stream,
    prime_windows,
    primes_below,
    primes_from,
    primes_from_value,
    sliding_window,
    take,
    twin_primes,
    window_sums,
)

FIRST_25 = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61]
FIRST_25 += [67, 71, 73, 79, 83, 89, 97]


class CountingSource:
    """Детермінований потік натуральних чисел із лічильником запитів."""

    def __init__(self, start=1, stop=None):
        self.requested = 0
        self._numbers = iter(count(start) if stop is None else range(start, stop))

    def __iter__(self):
        return self

    def __next__(self):
        self.requested += 1
        return next(self._numbers)


def is_prime_reference(n):
    return n >= 2 and all(n % d for d in range(2, int(n**0.5) + 1))


def test_first_primes():
    assert first_primes(25) == FIRST_25


def test_first_100_primes_match_reference():
    primes = first_primes(100)
    assert len(primes) == 100
    assert primes[-1] == 541
    assert primes == [n for n in range(2, 542) if is_prime_reference(n)]


def test_trial_division_matches_sieve():
    assert take(100, primes_from(naturals(1))) == first_primes(100)


def test_primes_from_skips_values_below_two():
    assert list(primes_from([-5, 0, 1, 2, 3, 4])) == [2, 3]
    assert list(primes_from([])) == []


def test_zero_primes_and_negative_n():
    assert first_primes(0) == []
    with pytest.raises(ValueError):
        first_primes(-1)


def test_nth_prime():
    assert nth_prime(1) == 2
    assert nth_prime(10) == 29
    assert nth_prime(100) == 541
    with pytest.raises(ValueError):
        nth_prime(0)


def test_primes_below_and_from_value():
    assert list(primes_below(2)) == []
    assert list(primes_below(30)) == [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]
    assert take(4, primes_from_value(20)) == [23, 29, 31, 37]
    assert take(2, primes_from_value(23)) == [23, 29]


def test_prime_stream_is_lazy_generator():
    stream = prime_stream()
    assert inspect.getgeneratorstate(stream) == inspect.GEN_CREATED
    assert next(stream) == 2
    assert next(stream) == 3


def test_laziness_requests_only_needed_values():
    source = CountingSource(start=2)
    assert take(5, primes_from(source)) == [2, 3, 5, 7, 11]
    assert source.requested == 10  # числа 2..11, жодного зайвого


def test_laziness_infinite_source_is_not_exhausted():
    source = CountingSource(start=1)
    stream = primes_from(source)
    assert take(3, stream) == [2, 3, 5]
    assert source.requested == 5
    assert take(2, stream) == [7, 11]  # потік продовжується з того самого місця
    assert source.requested == 11


def test_finite_source_ends_stream():
    assert list(primes_from(range(1, 20))) == [2, 3, 5, 7, 11, 13, 17, 19]
    assert list(primes_from(CountingSource(start=1, stop=1))) == []


def test_prime_windows():
    assert take(4, prime_windows(3)) == [(2, 3, 5), (3, 5, 7), (5, 7, 11), (7, 11, 13)]
    assert take(2, prime_windows(1)) == [(2,), (3,)]
    with pytest.raises(ValueError):
        next(prime_windows(0))


def test_sliding_window_edge_cases():
    assert list(sliding_window([1, 2, 3, 4], 3)) == [(1, 2, 3), (2, 3, 4)]
    assert list(sliding_window([1, 2], 3)) == []
    assert list(sliding_window([], 2)) == []
    with pytest.raises(ValueError):
        list(sliding_window([1], -1))


def test_take_drop_with_infinite_count():
    values = count(1)
    assert take(4, values) == [1, 2, 3, 4]
    assert take(3, values) == [5, 6, 7]
    assert list(islice(drop(10, count(0)), 3)) == [10, 11, 12]
    assert list(islice(drop(5, prime_stream()), 3)) == [13, 17, 19]


def test_take_drop_zero_and_negative():
    assert take(0, [1, 2]) == []
    assert list(drop(0, [1, 2])) == [1, 2]
    assert list(drop(5, [1, 2])) == []
    with pytest.raises(ValueError):
        take(-1, [])
    with pytest.raises(ValueError):
        drop(-1, [])


def test_prime_gaps_and_twin_primes():
    assert take(10, prime_gaps()) == [1, 2, 2, 4, 2, 4, 2, 4, 6, 2]
    assert take(5, twin_primes()) == [(3, 5), (5, 7), (11, 13), (17, 19), (29, 31)]


def test_prefix_sums_and_window_sums():
    assert take(6, prime_prefix_sums()) == [2, 5, 10, 17, 28, 41]
    assert take(4, window_sums(prime_stream(), 3)) == [10, 15, 23, 31]
    assert take(3, window_sums(naturals(1), 2)) == [3, 5, 7]


def test_naturals():
    assert take(3, naturals()) == [1, 2, 3]
    assert take(3, naturals(10)) == [10, 11, 12]


def test_large_prime_without_big_precomputed_list():
    assert nth_prime(1000) == 7919
