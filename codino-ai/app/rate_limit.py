"""Small in-memory sliding-window rate limiter.

Suitable for a single-process deployment. For multiple workers or servers,
replace it with a shared store such as Redis.
"""
from __future__ import annotations

import math
import time
from collections import deque
from collections.abc import Callable
from threading import Lock


class RateLimiter:
    def __init__(self, limit: int, window: float, clock: Callable[[], float] = time.monotonic) -> None:
        if limit <= 0:
            raise ValueError("limit must be positive")
        if window <= 0:
            raise ValueError("window must be positive")
        self.limit = int(limit)
        self.window = float(window)
        self._clock = clock
        self._hits: dict[str, deque[float]] = {}
        self._lock = Lock()

    def hit(self, key: str) -> int | None:
        """Record one request for ``key``.

        Returns ``None`` when the request is allowed, otherwise the number of
        seconds the caller should wait before retrying.
        """
        now = self._clock()
        cutoff = now - self.window
        with self._lock:
            bucket = self._hits.get(key)
            if bucket is None:
                bucket = deque()
                self._hits[key] = bucket
            while bucket and bucket[0] <= cutoff:
                bucket.popleft()
            if len(bucket) >= self.limit:
                retry_after = math.ceil(bucket[0] + self.window - now)
                return max(1, retry_after)
            bucket.append(now)
            if len(self._hits) > 1024:
                self._prune(cutoff)
            return None

    def reset(self) -> None:
        with self._lock:
            self._hits.clear()

    def _prune(self, cutoff: float) -> None:
        stale = [key for key, bucket in self._hits.items() if not bucket or bucket[-1] <= cutoff]
        for key in stale:
            self._hits.pop(key, None)
