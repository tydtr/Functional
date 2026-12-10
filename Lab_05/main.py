"""Демонстрація варіанта 2 — ліниві прості числа."""

from __future__ import annotations

from itertools import islice

from streams import (
    first_primes,
    naturals,
    nth_prime,
    prime_gaps,
    prime_prefix_sums,
    prime_stream,
    prime_windows,
    primes_below,
    primes_from,
    take,
    twin_primes,
    window_sums,
)


class CountingSource:
    """Потік натуральних чисел, що рахує, скільки значень з нього запитали."""

    def __init__(self) -> None:
        self.requested = 0
        self._numbers = naturals(1)

    def __iter__(self) -> CountingSource:
        return self

    def __next__(self) -> int:
        self.requested += 1
        return next(self._numbers)


def main() -> None:
    print("=== Лабораторна робота 5 — варіант 2 ===")
    print("1. Перші 20 простих:", first_primes(20))
    print("2. Прості менші за 50:", list(primes_below(50)))
    print("3. Вікна з 3 сусідніх простих:", take(6, prime_windows(3)))
    print("4. Різниці між сусідніми простими:", take(15, prime_gaps()))
    print("5. Прості-близнюки:", take(8, twin_primes()))
    print("6. Префіксні суми простих:", take(10, prime_prefix_sums()))
    print("7. Суми по вікнах з 4 простих:", take(6, window_sums(prime_stream(), 4)))
    print("8. 100-те просте число:", nth_prime(100))

    source = CountingSource()
    primes = take(5, primes_from(source))
    print("9. Лінивість: взято", primes, "— із джерела запитано", source.requested)
    same = list(islice(primes_from(naturals(1)), 100)) == first_primes(100)
    print("10. Пробне ділення та решето дають однакові перші 100:", same)


if __name__ == "__main__":
    main()
