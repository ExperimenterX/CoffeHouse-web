import threading
import time
from collections import defaultdict, deque

from fastapi import HTTPException, Request


class RateLimiter:
    """Sliding-window limiter held in memory: per process, reset on restart."""

    instances: list["RateLimiter"] = []

    def __init__(self, limit: int, window_seconds: int):
        self.limit = limit
        self.window = window_seconds
        self.hits: dict[str, deque] = defaultdict(deque)
        self.lock = threading.Lock()
        RateLimiter.instances.append(self)

    def check(self, key: str) -> None:
        now = time.monotonic()
        with self.lock:
            recent = self.hits[key]
            while recent and now - recent[0] > self.window:
                recent.popleft()
            if len(recent) >= self.limit:
                raise HTTPException(429, "Too many requests. Please try again shortly.")
            recent.append(now)

    def __call__(self, request: Request) -> None:
        self.check(request.client.host if request.client else "unknown")

    @classmethod
    def reset_all(cls) -> None:
        for limiter in cls.instances:
            limiter.hits.clear()
