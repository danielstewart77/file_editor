"""Thin client over the shared auth-service.

No password or session table lives in this process. `SESSION_COOKIE_NAME`
and `COOKIE_DOMAIN` must match auth-service's own cookie name and
`AUTH_COOKIE_DOMAIN` exactly; that equality is what makes one login work
across every personal site.
"""

from __future__ import annotations

import os

import httpx
from fastapi import HTTPException, Request

AUTH_SERVICE_URL = os.getenv("AUTH_SERVICE_URL", "http://127.0.0.1:8600")
SESSION_COOKIE_NAME = "auth_session"
COOKIE_DOMAIN = os.getenv("FILE_EDITOR_COOKIE_DOMAIN", "")
COOKIE_SECURE = os.getenv("FILE_EDITOR_COOKIE_SECURE", "true").lower() not in {"0", "false", "no"}


class LoginFailed(Exception):
    pass


def login(username: str, password: str) -> dict:
    """POST to auth-service. Raises LoginFailed on bad credentials."""
    try:
        resp = httpx.post(
            f"{AUTH_SERVICE_URL}/login",
            json={"username": username, "password": password},
            timeout=10.0,
        )
    except httpx.RequestError as exc:
        raise LoginFailed(f"auth-service unreachable: {exc}") from exc
    if resp.status_code != 200:
        raise LoginFailed(resp.json().get("detail", "login failed"))
    return resp.json()


def verify_token(token: str | None) -> dict | None:
    if not token:
        return None
    try:
        resp = httpx.get(
            f"{AUTH_SERVICE_URL}/verify",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5.0,
        )
    except httpx.RequestError:
        return None
    if resp.status_code != 200:
        return None
    return resp.json()


def revoke(token: str | None) -> None:
    if not token:
        return
    try:
        httpx.post(
            f"{AUTH_SERVICE_URL}/logout",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5.0,
        )
    except httpx.RequestError:
        pass


def get_current_user_from_request(request: Request) -> dict | None:
    return verify_token(request.cookies.get(SESSION_COOKIE_NAME))


def require_auth(request: Request) -> dict:
    user = get_current_user_from_request(request)
    if not user:
        raise HTTPException(status_code=401, detail="not authenticated")
    return user


def set_session_cookie(response, token: str) -> None:
    response.set_cookie(
        SESSION_COOKIE_NAME,
        token,
        httponly=True,
        samesite="lax",
        secure=COOKIE_SECURE,
        domain=COOKIE_DOMAIN or None,
        path="/",
    )


def clear_session_cookie(response) -> None:
    response.delete_cookie(SESSION_COOKIE_NAME, domain=COOKIE_DOMAIN or None, path="/")
