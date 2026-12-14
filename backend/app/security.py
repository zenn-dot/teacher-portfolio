"""Single-admin auth: a password from the environment and an HMAC-signed, expiring token."""
import base64
import hashlib
import hmac
import time
from collections import defaultdict, deque

from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from .config import settings

TOKEN_TTL = 60 * 60 * 8
bearer = HTTPBearer(auto_error=False)


def _sign(payload: str) -> str:
    # The password is part of the key, so changing it logs out old sessions.
    key = f"{settings.secret_key}:{settings.admin_password}".encode()
    digest = hmac.new(key, payload.encode(), hashlib.sha256).digest()
    return base64.urlsafe_b64encode(digest).decode().rstrip("=")


def create_token(now: float | None = None) -> str:
    expires = str(int((now or time.time()) + TOKEN_TTL))
    return f"{expires}.{_sign(expires)}"


def check_password(candidate: str) -> bool:
    return hmac.compare_digest(candidate.encode(), settings.admin_password.encode())


def require_admin(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)) -> None:
    if credentials:
        expires, _, signature = credentials.credentials.partition(".")
        if (
            expires.isdigit()
            and hmac.compare_digest(signature.encode(), _sign(expires).encode())
            and int(expires) > time.time()
        ):
            return
    raise HTTPException(401, "Sign in again to continue.")


class RateLimit:
    """In-memory sliding window per client IP. Enough for a single-process site."""

    def __init__(self, limit: int, seconds: int):
        self.limit, self.seconds = limit, seconds
        self.hits: dict[str, deque[float]] = defaultdict(deque)

    def __call__(self, request: Request) -> None:
        now = time.monotonic()
        hits = self.hits[request.client.host if request.client else "?"]
        while hits and now - hits[0] > self.seconds:
            hits.popleft()
        if len(hits) >= self.limit:
            raise HTTPException(429, "Too many attempts. Wait a few minutes and try again.")
        hits.append(now)
