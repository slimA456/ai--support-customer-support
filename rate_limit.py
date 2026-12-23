from collections import deque
from hashlib import sha256
from math import ceil
from threading import Lock
from time import monotonic

from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse


class SlidingWindowRateLimiter:

    def __init__(
        self,
        window_seconds: int = 60,
        max_keys: int = 4096,
        clock=monotonic
    ):

        self.window_seconds = window_seconds
        self.max_keys = max_keys
        self.clock = clock

        self._buckets = {}
        self._lock = Lock()


    def consume(
        self,
        key: str,
        limit: int
    ) -> int | None:

        with self._lock:

            now = self.clock()

            cutoff = now - self.window_seconds

            bucket = self._buckets.get(key)

            if bucket is None:

                if len(self._buckets) >= self.max_keys:

                    expired = [
                        existing_key
                        for existing_key, timestamps
                        in self._buckets.items()
                        if timestamps[-1] <= cutoff
                    ]

                    for expired_key in expired:

                        del self._buckets[expired_key]

                if len(self._buckets) >= self.max_keys:

                    return self.window_seconds

                bucket = deque()

                self._buckets[key] = bucket

            while bucket and bucket[0] <= cutoff:

                bucket.popleft()

            if len(bucket) >= limit:

                retry_after = (
                    bucket[0]
                    + self.window_seconds
                    - now
                )

                return max(1, ceil(retry_after))

            bucket.append(now)

            return None


    def reset(self):

        with self._lock:

            self._buckets.clear()


rate_limiter = SlidingWindowRateLimiter()


IP_LIMITS = {
    "/auth/login": 20,
    "/auth/register": 5
}


def check_public_rate_limit(
    request: Request
) -> JSONResponse | None:

    if request.method != "POST":

        return None

    path = request.url.path.rstrip("/")

    limit = IP_LIMITS.get(path)

    if limit is None:

        return None

    client_ip = (
        request.client.host
        if request.client
        else "unknown"
    )

    retry_after = rate_limiter.consume(
        key=f"ip:{path}:{client_ip}",
        limit=limit
    )

    if retry_after is None:

        return None

    return JSONResponse(
        status_code=429,
        content={
            "detail": "Too many requests. Please try again later."
        },
        headers={
            "Retry-After": str(retry_after)
        }
    )


def enforce_limit(
    key: str,
    limit: int
) -> None:

    retry_after = rate_limiter.consume(
        key=key,
        limit=limit
    )

    if retry_after is not None:

        raise HTTPException(
            status_code=429,
            detail="Too many requests. Please try again later.",
            headers={
                "Retry-After": str(retry_after)
            }
        )


def enforce_login_limit(email: str) -> None:

    normalized_email = email.strip().lower()

    email_key = sha256(
        normalized_email.encode("utf-8")
    ).hexdigest()

    enforce_limit(
        key=f"login:account:{email_key}",
        limit=10
    )


def enforce_chat_limit(customer_id: int) -> None:

    enforce_limit(
        key=f"chat:customer:{customer_id}",
        limit=10
    )

    enforce_limit(
        key="chat:global",
        limit=30
    )
