import pytest

from app import ApiError, build_client, make_flaky_transport
from closures import make_endpoint, make_fake_time, make_logger
from decorators import retries, timed

USER = {"id": 42, "name": "Alice"}


def make_client(outcomes, **overrides):
    logs = []
    clock, sleep = make_fake_time()
    transport, calls = make_flaky_transport(outcomes)
    options = {
        "sleep": sleep,
        "clock": clock,
        "logger": make_logger("API", logs.append),
    }
    options.update(overrides)
    endpoint = make_endpoint("https://api.test", token="t")
    return build_client(endpoint, transport, **options), calls, logs, clock


def test_success_on_first_attempt_makes_single_call():
    client, calls, logs, _clock = make_client([USER])
    assert client(42) == USER
    assert calls() == 1
    assert not any("[retries]" in line for line in logs)


def test_transient_errors_are_retried_until_success():
    outcomes = [TimeoutError("t"), ConnectionError("c"), USER]
    client, calls, logs, _clock = make_client(outcomes)
    assert client(42) == USER
    assert calls() == 3
    assert sum("[retries] attempt" in line for line in logs) == 2


def test_exhausted_attempts_raise_last_error():
    outcomes = [TimeoutError("1"), TimeoutError("2"), TimeoutError("3"), USER]
    client, calls, _logs, _clock = make_client(outcomes)
    with pytest.raises(TimeoutError, match="3"):
        client(42)
    assert calls() == 3  # четвертий результат не використано


def test_client_error_is_not_retried():
    client, calls, _logs, _clock = make_client([ApiError(404), USER])
    with pytest.raises(ApiError) as info:
        client(42)
    assert info.value.status == 404
    assert calls() == 1


def test_backoff_and_jitter_advance_fake_clock_deterministically():
    outcomes = [TimeoutError(), TimeoutError(), USER]
    client, _calls, logs, clock = make_client(
        outcomes, delay=0.1, backoff=2.0, jitter=0.02, random_fn=lambda: 0.5
    )
    client(42)
    # 0.1 + 0.01 і 0.2 + 0.01 секунди «сну»
    assert clock() == pytest.approx(0.32)
    assert logs[-1] == "[API] [timed] get_user took 320.000 ms"


def test_client_preserves_function_metadata():
    client, _calls, _logs, _clock = make_client([USER])
    assert client.__name__ == "get_user"
    assert client.__doc__ == "Отримує профіль користувача через зовнішнє API."
    assert hasattr(client, "__wrapped__")


def test_request_uses_endpoint_configuration():
    seen = []

    def transport(request):
        seen.append(request)
        return USER

    endpoint = make_endpoint("https://api.test", version="v3", timeout=2.5, token="k")
    clock, sleep = make_fake_time()
    client = build_client(
        endpoint, transport, sleep=sleep, clock=clock, logger=lambda _m: None
    )
    client(7)
    assert seen[0].url == "https://api.test/v3/users/7?fields=id%2Cname"
    assert seen[0].timeout == 2.5
    assert seen[0].headers["Authorization"] == "Bearer k"


def run_with_order(timed_outer):
    logs = []
    clock, sleep = make_fake_time()
    attempts = {"n": 0}

    def call():
        attempts["n"] += 1
        if attempts["n"] < 3:
            raise TimeoutError
        return "ok"

    retry_layer = retries(attempts=3, delay=0.1, backoff=2.0, sleep=sleep)
    time_layer = timed("call", unit="ms", logger=logs.append, clock=clock)
    if timed_outer:
        func = time_layer(retry_layer(call))
    else:
        func = retry_layer(time_layer(call))
    assert func() == "ok"
    return logs


def test_order_timed_outer_measures_all_attempts_in_one_log():
    logs = run_with_order(timed_outer=True)
    assert logs == ["[timed] call took 300.000 ms"]


def test_order_timed_inner_logs_every_attempt_without_sleep_time():
    logs = run_with_order(timed_outer=False)
    assert logs == ["[timed] call took 0.000 ms"] * 3
