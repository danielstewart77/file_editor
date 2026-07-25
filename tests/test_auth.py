import httpx
import pytest
import respx

import auth


@respx.mock
def test_login_success():
    respx.post(f"{auth.AUTH_SERVICE_URL}/login").mock(
        return_value=httpx.Response(200, json={"token": "tok123", "username": "daniel"})
    )
    result = auth.login("daniel", "secret")
    assert result["token"] == "tok123"


@respx.mock
def test_login_bad_credentials_raises():
    respx.post(f"{auth.AUTH_SERVICE_URL}/login").mock(
        return_value=httpx.Response(401, json={"detail": "bad username or password"})
    )
    with pytest.raises(auth.LoginFailed):
        auth.login("daniel", "wrong")


@respx.mock
def test_login_unreachable_raises_login_failed():
    respx.post(f"{auth.AUTH_SERVICE_URL}/login").mock(side_effect=httpx.ConnectError("refused"))
    with pytest.raises(auth.LoginFailed):
        auth.login("daniel", "secret")


@respx.mock
def test_verify_token_valid():
    respx.get(f"{auth.AUTH_SERVICE_URL}/verify").mock(
        return_value=httpx.Response(200, json={"user_id": "u1", "username": "daniel"})
    )
    assert auth.verify_token("tok123")["username"] == "daniel"


@respx.mock
def test_verify_token_invalid():
    respx.get(f"{auth.AUTH_SERVICE_URL}/verify").mock(return_value=httpx.Response(401))
    assert auth.verify_token("bad-token") is None


def test_verify_token_none_short_circuits():
    assert auth.verify_token(None) is None


@respx.mock
def test_revoke_calls_logout():
    route = respx.post(f"{auth.AUTH_SERVICE_URL}/logout").mock(return_value=httpx.Response(204))
    auth.revoke("tok123")
    assert route.called
