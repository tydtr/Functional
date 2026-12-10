import pytest

from decorators import reliable, retries, timed


def test_timed_uses_injected_clock_and_logger_and_preserves_metadata():
    ticks = iter([1.0, 1.012345])
    messages = []

    @timed("work", unit="ms", logger=messages.append, clock=lambda: next(ticks))
    def work(value: int) -> int:
        """Multiply a value."""
        return value * value

    assert work(5) == 25
    assert work.__name__ == "work"
    assert work.__doc__ == "Multiply a value."
    assert hasattr(work, "__wrapped__")
    assert messages == ["[timed] work took 12.345 ms"]


@pytest.mark.parametrize(
    "unit, expected", [("s", "0.500 s"), ("ms", "500.000 ms"), ("us", "500000.000 us")]
)
def test_timed_units(unit, expected):
    ticks = iter([0.0, 0.5])
    messages = []

    @timed(unit=unit, logger=messages.append, clock=lambda: next(ticks))
    def f():
        return 1

    f()
    assert expected in messages[0]


def test_timed_logs_even_when_function_raises():
    ticks = iter([0.0, 0.01])
    messages = []

    @timed(logger=messages.append, clock=lambda: next(ticks))
    def fail():
        raise RuntimeError("broken")

    with pytest.raises(RuntimeError):
        fail()
    assert len(messages) == 1


def test_timed_rejects_invalid_unit():
    with pytest.raises(ValueError):
        timed(unit="h")


def test_retries_succeeds_on_third_attempt_without_real_sleep():
    state = {"calls": 0, "sleeps": []}

    @retries(attempts=3, delay=0.1, backoff=2.0, sleep=state["sleeps"].append)
    def flaky():
        state["calls"] += 1
        if state["calls"] < 3:
            raise TimeoutError("temporary")
        return "ok"

    assert flaky() == "ok"
    assert state["calls"] == 3
    assert state["sleeps"] == [0.1, 0.2]


def test_retries_handles_both_timeout_and_connection_errors():
    errors = iter([TimeoutError("t"), ConnectionError("c")])

    @retries(attempts=3, sleep=lambda _s: None)
    def flaky():
        try:
            raise next(errors)
        except StopIteration:
            return "done"

    assert flaky() == "done"


def test_retries_raises_last_error_after_final_attempt():
    calls = []
    logs = []

    @retries(attempts=2, sleep=lambda _s: None, logger=logs.append)
    def always_fails():
        calls.append(1)
        raise TimeoutError(f"fail {len(calls)}")

    with pytest.raises(TimeoutError, match="fail 2"):
        always_fails()
    assert len(calls) == 2
    assert "failed after 2 attempts" in logs[-1]


def test_retries_does_not_retry_other_exceptions():
    calls = []
    sleeps = []

    @retries(attempts=5, sleep=sleeps.append)
    def broken():
        calls.append(1)
        raise ValueError("bad request")

    with pytest.raises(ValueError):
        broken()
    assert calls == [1]
    assert sleeps == []


def test_retries_backoff_is_exponential():
    sleeps = []

    @retries(attempts=4, delay=0.5, backoff=3.0, sleep=sleeps.append)
    def fail():
        raise ConnectionError

    with pytest.raises(ConnectionError):
        fail()
    assert sleeps == [0.5, 1.5, 4.5]


def test_retries_jitter_is_deterministic_with_injected_random():
    sleeps = []

    @retries(
        attempts=3,
        delay=0.1,
        backoff=2.0,
        jitter=0.04,
        sleep=sleeps.append,
        random_fn=lambda: 0.5,
    )
    def fail():
        raise TimeoutError

    with pytest.raises(TimeoutError):
        fail()
    assert sleeps == pytest.approx([0.12, 0.22])


def test_retries_without_jitter_never_calls_random():
    def forbidden():
        raise AssertionError("random_fn не має викликатися")

    @retries(attempts=2, delay=0.1, sleep=lambda _s: None, random_fn=forbidden)
    def fail():
        raise TimeoutError

    with pytest.raises(TimeoutError):
        fail()


def test_retries_preserves_metadata_and_arguments():
    @retries(attempts=2, sleep=lambda _s: None)
    def add(a, b=0):
        """Add numbers."""
        return a + b

    assert add(2, b=3) == 5
    assert add.__name__ == "add"
    assert add.__doc__ == "Add numbers."
    assert hasattr(add, "__wrapped__")


@pytest.mark.parametrize(
    "kwargs",
    [{"attempts": 0}, {"delay": -1}, {"jitter": -0.1}, {"backoff": 0.5}],
)
def test_retries_rejects_invalid_parameters(kwargs):
    with pytest.raises(ValueError):
        retries(**kwargs)


def test_single_attempt_means_no_retry_and_no_sleep():
    sleeps = []

    @retries(attempts=1, sleep=sleeps.append)
    def fail():
        raise TimeoutError

    with pytest.raises(TimeoutError):
        fail()
    assert sleeps == []


def test_reliable_composition_matches_manual_stacking():
    ticks = iter([0.0, 0.3])
    logs = []
    state = {"n": 0}

    @reliable(
        "job",
        attempts=3,
        delay=0.1,
        sleep=lambda _s: None,
        logger=logs.append,
        clock=lambda: next(ticks),
    )
    def job():
        """Job doc."""
        state["n"] += 1
        if state["n"] < 3:
            raise TimeoutError
        return state["n"]

    assert job() == 3
    assert job.__name__ == "job" and job.__doc__ == "Job doc."
    assert logs[-1] == "[timed] job took 300.000 ms"
    assert sum("[retries]" in line for line in logs) == 2
