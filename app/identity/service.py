"""PostgreSQL account and session operations."""

import hashlib
import os
import re
import secrets
from threading import BoundedSemaphore
from uuid import uuid4

import psycopg
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError
from psycopg.rows import dict_row

from .security import SESSION_SECONDS

passwords = PasswordHasher()
dummy_hash = passwords.hash(secrets.token_urlsafe(32))
password_slots = BoundedSemaphore(4)
WINDOW_SECONDS = 900
EMAIL = re.compile(r"[a-z0-9.!#$%&'*+/=?^_`{|}~-]+@[a-z0-9-]+(?:\.[a-z0-9-]+)+", re.ASCII)


def connect():
    url = os.getenv("DATABASE_URL")
    if not url:
        raise psycopg.OperationalError("Identity database is not configured")
    return psycopg.connect(url, connect_timeout=3, row_factory=dict_row)


def normalize_email(value):
    email = value.strip().lower()
    return email if len(email) <= 254 and EMAIL.fullmatch(email) else None


def digest(token):
    return hashlib.sha256(token.encode()).digest()


def create_account(conn, email, password_hash):
    return conn.execute(
        """
        INSERT INTO accounts (id, email, password_hash) VALUES (%s, %s, %s)
        ON CONFLICT (email) DO NOTHING RETURNING id
        """,
        (uuid4(), email, password_hash),
    ).fetchone()


def credential_snapshot(conn, email):
    return conn.execute(
        "SELECT id, password_hash, status FROM accounts WHERE email = %s", (email,)
    ).fetchone()


def authenticate(account, password):
    try:
        passwords.verify(account["password_hash"] if account else dummy_hash, password)
    except VerificationError:
        return None
    return account if account and account["status"] == "active" else None


def lock_authenticated_account(conn, account, email):
    if account is None:
        return None
    return conn.execute(
        """
        SELECT id FROM accounts
        WHERE id = %s AND email = %s AND password_hash = %s AND status = 'active'
        FOR UPDATE
        """,
        (account["id"], email, account["password_hash"]),
    ).fetchone()


def revoke_session(conn, token):
    if token:
        conn.execute(
            "UPDATE sessions SET revoked_at = now() WHERE token_digest = %s AND revoked_at IS NULL",
            (digest(token),),
        )


def create_session(conn, account_id, previous_token):
    revoke_session(conn, previous_token)
    token = secrets.token_urlsafe(32)
    conn.execute(
        """
        INSERT INTO sessions (id, account_id, token_digest, expires_at)
        VALUES (%s, %s, %s, now() + %s * interval '1 second')
        """,
        (uuid4(), account_id, digest(token), SESSION_SECONDS),
    )
    return token


def prune_sessions(conn):
    conn.execute("""
        DELETE FROM sessions WHERE id IN (
            SELECT id FROM sessions WHERE expires_at < now() - interval '7 days'
            ORDER BY expires_at, id LIMIT 100 FOR UPDATE SKIP LOCKED
        )
    """)


def current_account(conn, token):
    if not token:
        return None
    return conn.execute(
        """
        SELECT a.id, a.email, a.email_verified_at, a.mobile_verified_at
        FROM sessions s JOIN accounts a ON a.id = s.account_id
        WHERE s.token_digest = %s AND s.revoked_at IS NULL
          AND s.expires_at > now() AND a.status = 'active'
        """,
        (digest(token),),
    ).fetchone()


def consume_attempt(conn, action, email, peer):
    now = conn.execute(
        "SELECT floor(extract(epoch FROM statement_timestamp()))::bigint AS seconds"
    ).fetchone()["seconds"]
    window = now - now % WINDOW_SECONDS
    conn.execute("DELETE FROM identity_throttles WHERE window_start < %s", (window - WINDOW_SECONDS,))
    buckets = [(f"{action}:ip:{peer}", 10 if action == "sign-up" else 30)]
    if action == "sign-in":
        buckets.append((f"{action}:email:{digest(email).hex()}", 10))
    for bucket, limit in buckets:
        row = conn.execute(
            """
            INSERT INTO identity_throttles (bucket, window_start, attempts)
            VALUES (%s, %s, 1)
            ON CONFLICT (window_start, bucket)
            DO UPDATE SET attempts = identity_throttles.attempts + 1
            WHERE identity_throttles.attempts < %s
            RETURNING attempts
            """,
            (bucket, window, limit),
        ).fetchone()
        if row is None:
            return window + WINDOW_SECONDS - now
    return None
