# -*- coding: utf-8 -*-
"""Password hashing, sessions and small auth helpers."""

from __future__ import annotations

import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone


def now_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def expiry_str(days: int = 7) -> str:
    return (datetime.now(timezone.utc) + timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S")


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), bytes.fromhex(salt), 160_000
    )
    return f"{salt}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        salt, expected = stored.split("$", 1)
        digest = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), bytes.fromhex(salt), 160_000
        )
    except ValueError:
        return False
    return hmac.compare_digest(digest.hex(), expected)


def new_token() -> str:
    return secrets.token_urlsafe(32)


def new_csrf() -> str:
    return secrets.token_urlsafe(24)


def create_session(conn, user_id: int) -> tuple[str, str]:
    token = new_token()
    csrf = new_csrf()
    conn.execute(
        "INSERT INTO sessions (token, user_id, csrf_token, expires_at) VALUES (?, ?, ?, ?)",
        (token, user_id, csrf, expiry_str()),
    )
    return token, csrf


def delete_session(conn, token: str) -> None:
    if token:
        conn.execute("DELETE FROM sessions WHERE token = ?", (token,))


def get_cookie(environ, name: str) -> str:
    raw = environ.get("HTTP_COOKIE", "")
    for part in raw.split(";"):
        if "=" not in part:
            continue
        key, value = part.strip().split("=", 1)
        if key == name:
            return value
    return ""


def cookie_header(token: str, max_age: int = 604800) -> str:
    return (
        f"sb_session={token}; Path=/; HttpOnly; SameSite=Lax; Max-Age={max_age}"
    )


def clear_cookie_header() -> str:
    return "sb_session=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0"


def safe_next(value: str) -> str:
    """Only allow local redirects."""
    value = (value or "").strip()
    if not value.startswith("/") or value.startswith("//"):
        return "/"
    return value
