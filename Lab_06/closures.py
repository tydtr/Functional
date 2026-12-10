"""Замикання: конфігурація endpoint, логер, лічильник і фейковий час."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from urllib.parse import urlencode


@dataclass(frozen=True)
class ApiRequest:
    """Підготовлений запит до зовнішнього API."""

    url: str
    timeout: float
    headers: dict[str, str] = field(default_factory=dict)


def make_endpoint(
    base_url: str,
    *,
    version: str = "v1",
    timeout: float = 5.0,
    token: str | None = None,
) -> Callable[..., ApiRequest]:
    """Створює функцію побудови запитів; конфігурація зберігається в closure."""
    if not base_url:
        raise ValueError("base_url не може бути порожнім.")
    if timeout <= 0:
        raise ValueError("timeout має бути додатним.")
    root = f"{base_url.rstrip('/')}/{version.strip('/')}"
    headers = {"Accept": "application/json"}
    if token is not None:
        headers["Authorization"] = f"Bearer {token}"

    def build(path: str, **query: object) -> ApiRequest:
        url = f"{root}/{path.strip('/')}"
        if query:
            url += "?" + urlencode(sorted(query.items()))
        return ApiRequest(url=url, timeout=timeout, headers=dict(headers))

    return build


def make_logger(
    prefix: str, sink: Callable[[str], None] = print
) -> Callable[[str], None]:
    """Створює логер, який зберігає префікс у замиканні."""

    def log(message: str) -> None:
        sink(f"[{prefix}] {message}")

    return log


def make_counter(start: int = 0) -> Callable[[], int]:
    """Створює лічильник зі змінним станом, який зберігається в closure."""
    value = start

    def increment() -> int:
        nonlocal value
        value += 1
        return value

    return increment


def make_fake_time(
    start: float = 0.0,
) -> tuple[Callable[[], float], Callable[[float], None]]:
    """Повертає пару (clock, sleep), що ділять змінний «поточний час».

    sleep не чекає, а лише зсуває час уперед, тому тести й демонстрація
    детерміновані та виконуються миттєво.
    """
    now = start

    def clock() -> float:
        return now

    def sleep(seconds: float) -> None:
        nonlocal now
        now += seconds

    return clock, sleep
