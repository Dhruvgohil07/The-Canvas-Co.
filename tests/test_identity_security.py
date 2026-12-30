import pytest
from fastapi import HTTPException

from app.identity import security


@pytest.mark.parametrize("target", ["//other.test", "/%2fother.test", "/\\other.test", "https://other.test", "/%0aother.test"])
def test_unsafe_return_destinations_fall_back(target):
    assert security.safe_return(target) == "/account"


def test_local_return_can_keep_query():
    assert security.safe_return("/account?tab=orders") == "/account?tab=orders"


def test_csrf_is_bound_to_cookie_and_action_and_expires(monkeypatch):
    monkeypatch.setenv("IDENTITY_CSRF_SECRET", "s" * 32)
    monkeypatch.setattr(security.time, "time", lambda: 1000)
    token = security.csrf_token("first-browser", "sign-in")
    assert security.valid_csrf(token, "first-browser", "sign-in")
    assert not security.valid_csrf(token, "second-browser", "sign-in")
    assert not security.valid_csrf(token, "first-browser", "sign-up")
    assert not security.valid_csrf(token[:-1] + ("0" if token[-1] != "0" else "1"), "first-browser", "sign-in")
    monkeypatch.setattr(security.time, "time", lambda: 1000 + security.FORM_SECONDS)
    assert not security.valid_csrf(token, "first-browser", "sign-in")


def test_ownership_denies_other_accounts():
    security.require_owner("first", "first")
    for viewer in ("second", None):
        with pytest.raises(HTTPException) as error:
            security.require_owner(viewer, "first")
        assert error.value.status_code == 404
