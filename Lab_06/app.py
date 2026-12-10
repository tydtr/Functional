"""Надійний клієнт зовнішнього API: endpoint-closure, @retries і @timed."""

from __future__ import annotations

from collections.abc import Callable, Sequence

from closures import (
    ApiRequest,
    make_counter,
    make_endpoint,
    make_fake_time,
    make_logger,
)
from decorators import retries, timed

Transport = Callable[[ApiRequest], dict[str, object]]
Outcome = dict[str, object] | BaseException


class ApiError(Exception):
    """Помилка клієнта (наприклад, HTTP 404): повторювати такий запит марно."""

    def __init__(self, status: int) -> None:
        super().__init__(f"HTTP {status}")
        self.status = status


def make_flaky_transport(
    outcomes: Sequence[Outcome],
) -> tuple[Transport, Callable[[], int]]:
    """Імітує нестабільний API: по черзі віддає заздалегідь задані результати.

    Повертає транспорт і лічильник звернень (без реальної мережі).
    """
    queue = iter(outcomes)
    calls = make_counter()

    def transport(request: ApiRequest) -> dict[str, object]:
        calls()
        outcome = next(queue)
        if isinstance(outcome, BaseException):
            raise outcome
        return outcome

    return transport, lambda: calls() - 1


def build_client(
    endpoint: Callable[..., ApiRequest],
    transport: Transport,
    *,
    attempts: int = 3,
    delay: float = 0.1,
    backoff: float = 2.0,
    jitter: float = 0.0,
    sleep: Callable[[float], None],
    clock: Callable[[], float],
    logger: Callable[[str], None],
    random_fn: Callable[[], float] = lambda: 0.0,
) -> Callable[[int], dict[str, object]]:
    """Збирає клієнт: timed ззовні (усі спроби разом), retries всередині."""

    @timed("get_user", unit="ms", logger=logger, clock=clock)
    @retries(
        attempts=attempts,
        exceptions=(TimeoutError, ConnectionError),
        delay=delay,
        backoff=backoff,
        jitter=jitter,
        sleep=sleep,
        logger=logger,
        random_fn=random_fn,
    )
    def get_user(user_id: int) -> dict[str, object]:
        """Отримує профіль користувача через зовнішнє API."""
        return transport(endpoint(f"users/{user_id}", fields="id,name"))

    return get_user


def demo_scenario(title: str, outcomes: Sequence[Outcome]) -> None:
    logs: list[str] = []
    logger = make_logger("API", logs.append)
    clock, sleep = make_fake_time()
    transport, calls = make_flaky_transport(outcomes)
    endpoint = make_endpoint("https://api.example.com/", token="secret", timeout=2.0)
    client = build_client(
        endpoint,
        transport,
        jitter=0.02,
        sleep=sleep,
        clock=clock,
        logger=logger,
        random_fn=lambda: 0.5,
    )
    print(f"\n--- {title} ---")
    try:
        print("Результат:", client(42))
    except (TimeoutError, ConnectionError, ApiError) as error:
        print("Помилка:", repr(error))
    print("Звернень до API:", calls())
    for line in logs:
        print(" ", line)


def main() -> None:
    print("=== Лабораторна робота 6 — варіант 2 ===")
    request = make_endpoint("https://api.example.com/", token="secret")(
        "users/42", fields="id,name"
    )
    print("Запит:", request.url, "| timeout =", request.timeout)
    user = {"id": 42, "name": "Alice"}
    demo_scenario("Успіх з першої спроби", [user])
    demo_scenario(
        "Тимчасові збої, успіх на 3-й спробі",
        [TimeoutError("timeout"), ConnectionError("reset"), user],
    )
    demo_scenario(
        "Вичерпано спроби", [TimeoutError("t1"), TimeoutError("t2"), TimeoutError("t3")]
    )
    demo_scenario("Помилка клієнта не повторюється", [ApiError(404), user])


if __name__ == "__main__":
    main()
