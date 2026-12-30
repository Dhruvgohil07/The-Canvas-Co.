import os
import re
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from uuid import uuid4

import psycopg
import pytest
from alembic import command
from alembic.config import Config
from fastapi import HTTPException
from fastapi.testclient import TestClient

from app.identity import security, service
from app.identity.staff import change_permission
from app.main import app

PASSWORD = "a sufficiently long password"
EMAIL = "buyer@example.com"
SESSION = "__Host-canvas_session"


@pytest.fixture
def identity_database(isolated_database, monkeypatch):
    dsn, schema = isolated_database
    config = Config("alembic.ini")
    config.attributes.update(database_url=os.environ["TEST_DATABASE_URL"], schema=schema)
    command.upgrade(config, "head")
    monkeypatch.setenv("DATABASE_URL", dsn)
    monkeypatch.setenv("IDENTITY_CSRF_SECRET", "t" * 32)
    yield config


@pytest.fixture
def client(identity_database):
    with TestClient(app, base_url="https://testserver") as browser:
        yield browser


def csrf(response):
    assert response.status_code == 200
    return re.search(r'name="csrf_token" value="([^"]+)"', response.text)[1]


def enter(client, action="sign-up", email=EMAIL, password=PASSWORD, **fields):
    token = csrf(client.get(f"/{action}"))
    return client.post(
        f"/{action}",
        data={"email": email, "password": password, "csrf_token": token, **fields},
        follow_redirects=False,
    )


def test_signup_account_rotation_and_signout(client):
    signup = enter(client, email=" Buyer@Example.com ", return_to="//outside.test")
    assert signup.status_code == 303
    assert signup.headers["location"] == "/account"
    cookie = signup.headers.get_list("set-cookie")[0].lower()
    assert all(flag in cookie for flag in ("secure", "httponly", "samesite=lax", "path=/"))
    original = client.cookies.get(SESSION)
    assert EMAIL in client.get("/account").text
    with service.connect() as conn:
        account = conn.execute("SELECT * FROM accounts").fetchone()
        assert account["password_hash"].startswith("$argon2id$")
        assert account["email_verified_at"] is None
        stored = conn.execute("SELECT token_digest FROM sessions").fetchone()
        assert stored["token_digest"] == service.digest(original)

    assert enter(client, "sign-in").status_code == 303
    assert client.cookies.get(SESSION) != original
    with service.connect() as conn:
        assert service.current_account(conn, original) is None
    token = csrf(client.get("/account"))
    assert client.post("/sign-out", data={"unexpected": "field"}).status_code == 403
    current = client.cookies.get(SESSION)
    logout = client.post("/sign-out", data={"csrf_token": token}, follow_redirects=False)
    assert logout.status_code == 303
    assert logout.headers["location"] == "/"
    assert client.cookies.get(SESSION) is None
    with service.connect() as conn:
        assert service.current_account(conn, current) is None


def test_private_account_expiry_and_invalid_cookie(client):
    assert client.get("/account", follow_redirects=False).headers["location"].startswith("/sign-in?")
    assert enter(client).status_code == 303
    token = csrf(client.get("/account"))
    assert client.get("/account").headers["cache-control"] == "no-store"
    with service.connect() as conn:
        conn.execute("UPDATE sessions SET expires_at = now()")
    response = client.post("/sign-out", data={"csrf_token": token}, follow_redirects=False)
    assert response.status_code == 401
    assert 'href="/sign-in"' in response.text
    client.cookies.clear()
    client.cookies.set(SESSION, "a" * 43)
    assert client.get("/account", follow_redirects=False).status_code == 303


def test_entry_validates_csrf_form_size_and_generic_credentials(client):
    assert client.post("/sign-in", data={"email": EMAIL}).status_code == 403
    assert client.post("/sign-in", data={"email": "a" * 9000}).status_code == 413
    assert enter(client).status_code == 303
    wrong = enter(client, "sign-in", password="wrong")
    missing = enter(client, "sign-in", email="unknown@example.com", password="wrong")
    assert wrong.status_code == missing.status_code == 422
    assert "Unable to complete account entry." in wrong.text and "Unable to complete account entry." in missing.text
    token = csrf(client.get("/sign-up"))
    assert client.post("/sign-in", data={"csrf_token": token}).status_code == 403


def test_throttle_rejects_before_password_verification(client, monkeypatch):
    with service.connect() as conn:
        for _ in range(10):
            assert service.consume_attempt(conn, "sign-in", EMAIL, "other") is None

    def unexpected_authentication(*args):
        pytest.fail("Rate-limited requests must not verify a password")

    monkeypatch.setattr(service, "authenticate", unexpected_authentication)
    response = enter(client, "sign-in")
    assert response.status_code == 429
    assert 0 < int(response.headers["retry-after"]) <= service.WINDOW_SECONDS
    with service.connect() as conn:
        conn.execute("UPDATE identity_throttles SET window_start = window_start - 1800")
        assert service.consume_attempt(conn, "sign-in", EMAIL, "other") is None
        assert conn.execute("SELECT min(window_start) = max(window_start) AS clean FROM identity_throttles").fetchone()["clean"]


def test_migration_constraints_and_concurrent_signup(identity_database):
    def create():
        password_hash = service.passwords.hash(PASSWORD)
        with service.connect() as conn:
            return service.create_account(conn, EMAIL, password_hash)

    with ThreadPoolExecutor(max_workers=2) as workers:
        results = list(workers.map(lambda _: create(), range(2)))
    account, = [result for result in results if result]
    with service.connect() as conn:
        assert conn.execute("SELECT count(*) AS total FROM accounts").fetchone()["total"] == 1
        with pytest.raises(psycopg.errors.ForeignKeyViolation), conn.transaction():
            conn.execute("INSERT INTO staff_permissions VALUES (%s, 'support')", (uuid4(),))
        conn.execute("INSERT INTO staff_permissions VALUES (%s, 'support')", (account["id"],))
        with pytest.raises(psycopg.errors.UniqueViolation), conn.transaction():
            conn.execute("INSERT INTO staff_permissions VALUES (%s, 'support')", (account["id"],))
    command.downgrade(identity_database, "base")
    with service.connect() as conn:
        assert conn.execute("SELECT to_regclass('accounts') AS relation").fetchone()["relation"] is None


def test_stale_csrf_cannot_sign_out_another_account(client):
    assert enter(client).status_code == 303
    old_token = csrf(client.get("/account"))
    assert enter(client, email="second@example.com").status_code == 303
    response = client.get("/account")
    assert "second@example.com" in response.text
    assert EMAIL not in response.text
    assert client.post("/sign-out", data={"csrf_token": old_token}).status_code == 403


def test_permission_grant_and_revocation_use_same_session(client):
    assert enter(client).status_code == 303
    session = client.cookies.get(SESSION)
    with service.connect() as conn:
        account_id = service.current_account(conn, session)["id"]
        with pytest.raises(HTTPException) as error:
            security.require_permission(conn, account_id, "seller_review")
        assert error.value.status_code == 403
        with pytest.raises(ValueError, match="verified email"):
            change_permission(conn, "grant", EMAIL, "seller_review")
        conn.execute("UPDATE accounts SET email_verified_at = now() WHERE id = %s", (account_id,))
        change_permission(conn, "grant", "Buyer@Example.com", "seller_review")
    with service.connect() as conn:
        assert service.current_account(conn, session)["id"] == account_id
        security.require_permission(conn, account_id, "seller_review")
        with pytest.raises(HTTPException, match="Permission required"):
            security.require_permission(conn, account_id, "refunds")
        change_permission(conn, "revoke", EMAIL, "seller_review")
    with service.connect() as conn:
        assert service.current_account(conn, session)["id"] == account_id
        with pytest.raises(HTTPException, match="Permission required"):
            security.require_permission(conn, account_id, "seller_review")


def test_concurrent_throttle_caps_committed_attempts(identity_database):
    def attempt(index):
        with service.connect() as conn:
            return service.consume_attempt(conn, "sign-in", EMAIL, f"peer-{index}")

    with ThreadPoolExecutor(max_workers=4) as workers:
        results = list(workers.map(attempt, range(12)))
    assert results.count(None) == 10


def test_account_forms_have_labels_and_native_submit(client):
    form = client.get("/sign-up")
    assert form.status_code == 200
    for field in ("email", "password"):
        assert f'<label for="{field}">' in form.text
        assert f'id="{field}"' in form.text
    assert 'aria-describedby="password-hint"' in form.text
    assert '<button type="submit">' in form.text


def test_changed_credentials_cannot_issue_session(client, monkeypatch):
    assert enter(client).status_code == 303
    original_token = client.cookies.get(SESSION)
    connect = service.connect
    authenticate = service.authenticate
    connections_open = 0

    @contextmanager
    def tracked_connection():
        nonlocal connections_open
        connections_open += 1
        try:
            with connect() as conn:
                yield conn
        finally:
            connections_open -= 1

    def verify_then_change(account, password):
        assert connections_open == 0
        verified = authenticate(account, password)
        with connect() as conn:
            conn.execute(
                "UPDATE accounts SET password_hash = %s WHERE id = %s",
                (service.dummy_hash, account["id"]),
            )
        return verified

    monkeypatch.setattr(service, "connect", tracked_connection)
    monkeypatch.setattr(service, "authenticate", verify_then_change)
    assert enter(client, "sign-in").status_code == 422
    assert client.cookies.get(SESSION) == original_token
    with connect() as conn:
        assert conn.execute("SELECT count(*) AS total FROM sessions").fetchone()["total"] == 1


def test_busy_password_capacity_returns_retryable_error(client):
    slots = service.password_slots
    for _ in range(4):
        assert slots.acquire(blocking=False)
    try:
        response = enter(client)
        assert response.status_code == 503
        assert response.headers["retry-after"] == "1"
    finally:
        for _ in range(4):
            slots.release()
    assert enter(client).status_code == 303


def test_session_cleanup_is_bounded_and_preserves_active_sessions(client):
    assert enter(client).status_code == 303
    token = client.cookies.get(SESSION)
    with service.connect() as conn:
        account_id = service.current_account(conn, token)["id"]
        with conn.cursor() as cursor:
            cursor.executemany(
                """
                INSERT INTO sessions (id, account_id, token_digest, expires_at, revoked_at)
                VALUES (%s, %s, %s, now() - interval '8 days', %s)
                """,
                [
                    (uuid4(), account_id, service.digest(str(index)), None)
                    for index in range(101)
                ],
            )
        service.prune_sessions(conn)
        assert conn.execute("SELECT count(*) AS total FROM sessions").fetchone()["total"] == 2
        assert service.current_account(conn, token)["id"] == account_id
