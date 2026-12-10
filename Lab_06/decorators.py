"""Параметризовані декоратори таймінгу та повторних спроб (retries)."""

from __future__ import annotations

import functools
import random
import time
from collections.abc import Callable
from typing import Literal, ParamSpec, TypeVar

P = ParamSpec("P")
R = TypeVar("R")


def timed(
    label: str | None = None,
    *,
    unit: Literal["s", "ms", "us"] = "ms",
    logger: Callable[[str], None] = print,
    clock: Callable[[], float] = time.perf_counter,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Фабрика декоратора, що вимірює час виконання функції."""
    if unit not in ("s", "ms", "us"):
        raise ValueError("unit має бути 's', 'ms' або 'us'.")
    factor = {"s": 1.0, "ms": 1e3, "us": 1e6}[unit]

    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        name = label or func.__name__

        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            started = clock()
            try:
                return func(*args, **kwargs)
            finally:
                elapsed = (clock() - started) * factor
                logger(f"[timed] {name} took {elapsed:.3f} {unit}")

        return wrapper

    return decorator


def retries(
    attempts: int = 3,
    exceptions: tuple[type[BaseException], ...] = (TimeoutError, ConnectionError),
    delay: float = 0.0,
    backoff: float = 1.0,
    jitter: float = 0.0,
    *,
    sleep: Callable[[float], None] = time.sleep,
    logger: Callable[[str], None] = lambda _message: None,
    random_fn: Callable[[], float] = random.random,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Повторює виклик після заданих винятків із backoff та jitter.

    Затримка перед спробою i + 1: delay * backoff**(i - 1) + random_fn() * jitter.
    Інші винятки (не з ``exceptions``) пробрасуються одразу, без повторів.
    """
    if attempts < 1:
        raise ValueError("attempts має бути не менше 1.")
    if delay < 0 or jitter < 0 or backoff < 1:
        raise ValueError("delay і jitter мають бути >= 0, backoff — >= 1.")

    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            last_error: BaseException | None = None
            for attempt in range(1, attempts + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as error:
                    last_error = error
                    if attempt == attempts:
                        logger(f"[retries] failed after {attempt} attempts: {error!r}")
                        break
                    wait = delay * (backoff ** (attempt - 1))
                    if jitter:
                        wait += random_fn() * jitter
                    logger(
                        f"[retries] attempt {attempt} failed: {error!r}; "
                        f"wait {wait:.3f}s"
                    )
                    sleep(wait)
            assert last_error is not None
            raise last_error

        return wrapper

    return decorator


def reliable(
    label: str | None = None,
    *,
    attempts: int = 3,
    exceptions: tuple[type[BaseException], ...] = (TimeoutError, ConnectionError),
    delay: float = 0.0,
    backoff: float = 1.0,
    jitter: float = 0.0,
    unit: Literal["s", "ms", "us"] = "ms",
    sleep: Callable[[float], None] = time.sleep,
    logger: Callable[[str], None] = print,
    clock: Callable[[], float] = time.perf_counter,
    random_fn: Callable[[], float] = random.random,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Композиція timed(retries(func)): час вимірюється для всіх спроб разом."""
    retry_layer = retries(
        attempts,
        exceptions,
        delay,
        backoff,
        jitter,
        sleep=sleep,
        logger=logger,
        random_fn=random_fn,
    )
    timing_layer = timed(label, unit=unit, logger=logger, clock=clock)

    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        return timing_layer(retry_layer(func))

    return decorator
