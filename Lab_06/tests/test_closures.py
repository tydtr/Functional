import pytest

from closures import (
    ApiRequest,
    make_counter,
    make_endpoint,
    make_fake_time,
    make_logger,
)


def test_counter_keeps_state_via_nonlocal():
    counter = make_counter(4)
    assert counter() == 5
    assert counter() == 6


def test_counters_are_independent():
    first, second = make_counter(), make_counter(10)
    assert (first(), first(), second()) == (1, 2, 11)


def test_logger_closes_over_prefix():
    messages = []
    logger = make_logger("TEST", messages.append)
    logger("ready")
    assert messages == ["[TEST] ready"]


def test_endpoint_builds_url_from_closure_config():
    build = make_endpoint("https://api.test/", version="v2", timeout=3.0, token="abc")
    request = build("/users/7/")
    assert isinstance(request, ApiRequest)
    assert request.url == "https://api.test/v2/users/7"
    assert request.timeout == 3.0
    assert request.headers["Authorization"] == "Bearer abc"


def test_endpoint_query_is_sorted_and_encoded():
    build = make_endpoint("https://api.test")
    assert build("items", b="x y", a=1).url == "https://api.test/v1/items?a=1&b=x+y"


def test_endpoint_without_token_has_no_authorization_header():
    request = make_endpoint("https://api.test")("ping")
    assert "Authorization" not in request.headers


def test_endpoint_requests_do_not_share_headers():
    build = make_endpoint("https://api.test", token="t")
    first = build("a")
    first.headers["X-Extra"] = "1"
    assert "X-Extra" not in build("b").headers


@pytest.mark.parametrize("kwargs", [{"base_url": ""}, {"base_url": "x", "timeout": 0}])
def test_endpoint_rejects_invalid_config(kwargs):
    with pytest.raises(ValueError):
        make_endpoint(**kwargs)


def test_fake_time_sleep_advances_clock():
    clock, sleep = make_fake_time(10.0)
    assert clock() == 10.0
    sleep(0.5)
    sleep(1.5)
    assert clock() == 12.0
