"""The real thing being protected here: this process has read/write access
to /home/daniel/ (bind-mounted whole-home in production). Every route that
touches the filesystem must require a valid session; only /health stays open
for orchestration."""

from __future__ import annotations

from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

import api_server
import auth
import file_system

PROTECTED_ROUTES = [
    ("GET", "/api/files/list", {}),
    ("GET", "/api/files/read", {"params": {"file_path": "/home/daniel/Storage/Dev/x"}}),
    ("POST", "/api/files/save", {"json": {"file_path": "/home/daniel/Storage/Dev/x", "content": "hi"}}),
    ("POST", "/api/files/create", {"json": {"file_path": "/home/daniel/Storage/Dev/x"}}),
    ("POST", "/api/files/mkdir", {"json": {"dir_path": "/home/daniel/Storage/Dev/x"}}),
    ("DELETE", "/api/files/delete", {"json": {"path": "/home/daniel/Storage/Dev/x"}}),
    ("GET", "/api/files/exists", {"params": {"file_path": "/home/daniel/Storage/Dev/x"}}),
    ("GET", "/auth/verify", {}),
]


@pytest.fixture
def client():
    return TestClient(api_server.app)


@pytest.mark.parametrize("method,path,kwargs", PROTECTED_ROUTES)
def test_protected_routes_401_without_a_session(client, method, path, kwargs):
    with patch.object(auth, "verify_token", return_value=None):
        resp = client.request(method, path, **kwargs)
    assert resp.status_code == 401


def test_health_stays_open(client):
    resp = client.get("/health")
    assert resp.status_code == 200


def test_authenticated_list_files_succeeds(client, tmp_path, monkeypatch):
    (tmp_path / "hello.txt").write_text("hi")
    monkeypatch.setattr(file_system, "ALLOWED_DIRS", [str(tmp_path)])
    with patch.object(auth, "verify_token", return_value={"username": "daniel"}):
        client.cookies.set(auth.SESSION_COOKIE_NAME, "tok123")
        resp = client.get("/api/files/list", params={"path": str(tmp_path)})
    assert resp.status_code == 200
    names = [item["name"] for item in resp.json()]
    assert "hello.txt" in names


def test_login_sets_the_shared_cookie(client):
    with patch.object(
        auth, "login", return_value={"token": "tok123", "username": "daniel"}
    ):
        resp = client.post("/login", json={"username": "daniel", "password": "secret"})
    assert resp.status_code == 200
    assert auth.SESSION_COOKIE_NAME in resp.headers.get("set-cookie", "")


def test_login_failure_is_401():
    client = TestClient(api_server.app)
    with patch.object(auth, "login", side_effect=auth.LoginFailed("bad username or password")):
        resp = client.post("/login", json={"username": "daniel", "password": "wrong"})
    assert resp.status_code == 401
