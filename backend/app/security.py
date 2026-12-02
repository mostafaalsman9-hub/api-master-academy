import datetime as dt
import hashlib
import hmac
import os
import secrets
import time
from collections import defaultdict, deque

import jwt
from fastapi import Depends, Header, HTTPException, Request
from sqlalchemy.orm import Session

from . import config
from .db import get_db
from .models import User

ITER = 200_000


def hash_password(pw: str) -> str:
    salt = os.urandom(16)
    dk = hashlib.pbkdf2_hmac("sha256", pw.encode(), salt, ITER)
    return f"pbkdf2${ITER}${salt.hex()}${dk.hex()}"


def verify_password(pw: str, stored: str) -> bool:
    try:
        _, it, salt, dk = stored.split("$")
        calc = hashlib.pbkdf2_hmac("sha256", pw.encode(), bytes.fromhex(salt), int(it))
        return hmac.compare_digest(calc.hex(), dk)
    except Exception:
        return False


def _utcnow() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)


def make_token(user_id: int, kind: str, minutes: int = 0, days: int = 0, jti: str | None = None) -> str:
    payload = {
        "sub": str(user_id),
        "typ": kind,
        "exp": _utcnow() + dt.timedelta(minutes=minutes, days=days),
        "iat": _utcnow(),
        "jti": jti or secrets.token_hex(16),
    }
    return jwt.encode(payload, config.SECRET_KEY, algorithm="HS256")


def decode_token(token: str, kind: str) -> dict:
    try:
        data = jwt.decode(token, config.SECRET_KEY, algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        raise HTTPException(401, "token_expired")
    except jwt.PyJWTError:
        raise HTTPException(401, "invalid_token")
    if data.get("typ") != kind:
        raise HTTPException(401, "wrong_token_type")
    return data


def current_user(authorization: str | None = Header(default=None), db: Session = Depends(get_db)) -> User:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(401, "missing_bearer_token")
    data = decode_token(authorization[7:].strip(), "access")
    user = db.get(User, int(data["sub"]))
    if not user or not user.active:
        raise HTTPException(401, "user_disabled_or_missing")
    return user


def admin_user(user: User = Depends(current_user)) -> User:
    if user.role != "admin":
        raise HTTPException(403, "admin_only")
    return user


# --- simple in-memory sliding-window rate limiter (per client IP + bucket) ---
_hits: dict[str, deque] = defaultdict(deque)


def _limit(request: Request, bucket: str, limit: int):
    ip = request.client.host if request.client else "?"
    fwd = request.headers.get("x-forwarded-for")
    if fwd:
        ip = fwd.split(",")[0].strip()
    key = f"{bucket}:{ip}"
    q = _hits[key]
    t = time.monotonic()
    while q and t - q[0] > 60:
        q.popleft()
    if len(q) >= limit:
        raise HTTPException(429, "rate_limited")
    q.append(t)


def rate_limit(request: Request):
    _limit(request, "g", config.RATE_LIMIT_PER_MIN)


def auth_rate_limit(request: Request):
    _limit(request, "a", config.AUTH_RATE_LIMIT_PER_MIN)


def reset_rate_limits():
    _hits.clear()
