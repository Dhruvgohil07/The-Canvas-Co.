"""Browser session policy and server-side access checks."""

import hmac
import os
import re
import secrets
import time
from ipaddress import ip_address
from urllib.parse import unquote, urlsplit

from fastapi import HTTPException

SESSION_SECONDS = 8 * 60 * 60
FORM_SECONDS = 30 * 60
TOKEN = re.compile(r"[A-Za-z0-9_-]{43}")
PERMISSIONS = ("seller_review", "shipping_fees", "fulfillment", "support", "refunds")


def safe_return(value):
    if not value or len(value) > 2048:
        return "/account"
    decoded = unquote(value)
    if (
        not value.startswith("/") or not decoded.startswith("/") or decoded.startswith("//")
        or any(char == "\\" or ord(char) <= 32 or ord(char) == 127 for char in decoded)
    ):
        return "/account"
    parsed = urlsplit(value)
    return value if not parsed.netloc and not parsed.scheme else "/account"


def cookie_policy(request):
    host = request.url.hostname
    local = False
    if request.url.scheme == "http" and request.client and os.getenv("IDENTITY_ALLOW_LOCAL_HTTP") == "1":
        try:
            local = ip_address(request.client.host).is_loopback and host in {
                "localhost", "127.0.0.1", "::1"
            }
        except ValueError:
            pass
    if request.url.scheme != "https" and not local:
        raise HTTPException(400, "Account pages require HTTPS")
    return local, {
        "secure": not local, "httponly": True, "samesite": "lax", "path": "/",
    }


def cookie_token(request, name):
    value = request.cookies.get(name, "")
    return value if TOKEN.fullmatch(value) else None


def csrf_token(binding, purpose):
    secret = os.getenv("IDENTITY_CSRF_SECRET", "")
    if len(secret.encode()) < 32:
        raise HTTPException(503, "Account service is unavailable")
    expires = int(time.time()) + FORM_SECONDS
    payload = f"{purpose}:{binding}:{expires}"
    signature = hmac.digest(secret.encode(), payload.encode(), "sha256").hex()
    return f"{expires}.{signature}"


def valid_csrf(value, binding, purpose):
    if not binding or not re.fullmatch(r"[0-9]{1,12}\.[0-9a-f]{64}", value):
        return False
    expires, signature = value.split(".")
    if not int(time.time()) < int(expires) <= int(time.time()) + FORM_SECONDS:
        return False
    secret = os.getenv("IDENTITY_CSRF_SECRET", "")
    if len(secret.encode()) < 32:
        raise HTTPException(503, "Account service is unavailable")
    payload = f"{purpose}:{binding}:{expires}"
    expected = hmac.digest(secret.encode(), payload.encode(), "sha256").hex()
    return secrets.compare_digest(signature, expected)


def require_owner(account_id, owner_id):
    if account_id is None or account_id != owner_id:
        raise HTTPException(404, "Resource not found")


def require_permission(conn, account_id, permission):
    grant = conn.execute(
        """
        SELECT 1 FROM staff_permissions p JOIN accounts a ON a.id = p.account_id
        WHERE p.account_id = %s AND p.permission = %s
          AND a.status = 'active' AND a.email_verified_at IS NOT NULL
        """,
        (account_id, permission),
    ).fetchone()
    if not grant:
        raise HTTPException(403, "Permission required")
