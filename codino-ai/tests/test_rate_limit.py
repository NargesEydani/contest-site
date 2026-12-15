from __future__ import annotations

import pytest

from app.rate_limit import RateLimiter


class FakeClock:
    def __init__(self) -> None:
        self.now = 1000.0

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


def test_allows_up_to_limit_then_blocks() -> None:
    clock = FakeClock()
    limiter = RateLimiter(limit=3, window=10, clock=clock)
    assert limiter.hit("a") is None
    assert limiter.hit("a") is None
    assert limiter.hit("a") is None
    retry = limiter.hit("a")
    assert retry is not None and retry >= 1
    assert limiter.hit("b") is None


def test_allows_again_after_window_passes() -> None:
    clock = FakeClock()
    limiter = RateLimiter(limit=2, window=10, clock=clock)
    assert limiter.hit("a") is None
    clock.advance(4)
    assert limiter.hit("a") is None
    blocked = limiter.hit("a")
    assert blocked == 6
    clock.advance(6)
    assert limiter.hit("a") is None


def test_retry_after_is_at_least_one_second() -> None:
    clock = FakeClock()
    limiter = RateLimiter(limit=1, window=1, clock=clock)
    assert limiter.hit("a") is None
    clock.advance(0.9)
    assert limiter.hit("a") == 1


def test_key_isolation_and_reset() -> None:
    clock = FakeClock()
    limiter = RateLimiter(limit=1, window=60, clock=clock)
    assert limiter.hit("a") is None
    assert limiter.hit("a") is not None
    assert limiter.hit("b") is None
    limiter.reset()
    assert limiter.hit("a") is None


@pytest.mark.parametrize("kwargs", [{"limit": 0, "window": 10}, {"limit": 1, "window": 0}])
def test_invalid_configuration(kwargs: dict[str, int]) -> None:
    with pytest.raises(ValueError):
        RateLimiter(**kwargs)
