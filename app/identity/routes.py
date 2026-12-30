"""Server-rendered account entry and session routes."""

import secrets
from pathlib import Path
from urllib.parse import urlencode

import psycopg
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.routing import APIRoute
from fastapi.templating import Jinja2Templates
from starlette.formparsers import FormParser

from . import security, service

templates = Jinja2Templates(directory=Path(__file__).resolve().parents[1] / "templates")
MAX_FORM_BYTES = 8192
MAX_PASSWORD_BYTES = 256


class IdentityRoute(APIRoute):
    def get_route_handler(self):
        handler = super().get_route_handler()

        async def handle(request):
            try:
                response = await handler(request)
            except psycopg.Error:
                response = render(request, message="Account service is unavailable.", status=503)
            except HTTPException as error:
                response = render(request, message=error.detail, status=error.status_code)
            response.headers["Cache-Control"] = "no-store"
            return response

        return handle


router = APIRouter(route_class=IdentityRoute)


def render(request, *, status=200, **context):
    return templates.TemplateResponse(
        request=request, name="auth_form.html", context=context, status_code=status
    )


async def form_fields(request: Request):
    if request.headers.get("content-type", "").split(";")[0].strip().lower() != "application/x-www-form-urlencoded":
        raise HTTPException(422, "Submit the account form as URL-encoded fields.")

    async def bounded_stream():
        size = 0
        async for chunk in request.stream():
            size += len(chunk)
            if size > MAX_FORM_BYTES:
                raise HTTPException(413, "Account form is too large.")
            yield chunk

    form = await FormParser(request.headers, bounded_stream()).parse()
    fields = dict(form)
    if len(fields) != len(form.multi_items()):
        raise HTTPException(422, "Submit each account form field once.")
    return fields


def entry_form(request, action, target, *, message=None, status=200):
    local, options = security.cookie_policy(request)
    _, anonymous_cookie = cookie_names(local)
    binding = security.cookie_token(request, anonymous_cookie) or secrets.token_urlsafe(32)
    response = render(
        request, action=action, target=target, message=message, status=status,
        csrf=security.csrf_token(binding, action),
    )
    response.set_cookie(anonymous_cookie, binding, max_age=security.FORM_SECONDS, **options)
    return response


def cookie_names(local):
    return ("canvas_session", "canvas_form") if local else ("__Host-canvas_session", "__Host-canvas_form")


@router.get("/sign-in")
@router.get("/sign-up")
def entry(request: Request):
    return entry_form(request, request.url.path[1:], security.safe_return(request.query_params.get("return_to")))


@router.post("/sign-in")
@router.post("/sign-up")
def submit_entry(request: Request, form: dict = Depends(form_fields)):
    action = request.url.path[1:]
    local, options = security.cookie_policy(request)
    session_cookie, anonymous_cookie = cookie_names(local)
    binding = security.cookie_token(request, anonymous_cookie)
    if not security.valid_csrf(form.get("csrf_token", ""), binding, action):
        raise HTTPException(403, "Invalid form token. Reload the form and try again.")
    target = security.safe_return(form.get("return_to"))
    email = service.normalize_email(form.get("email", ""))
    password = form.get("password", "")
    if not email or not password or len(password.encode()) > MAX_PASSWORD_BYTES:
        return entry_form(request, action, target, message="Enter a valid email and password.", status=422)
    if action == "sign-up" and len(password) < 15:
        return entry_form(request, action, target, message="Use at least 15 password characters.", status=422)

    with service.connect() as conn:
        retry_after = service.consume_attempt(
            conn, action, email, request.client.host if request.client else "unknown"
        )
    if retry_after:
        response = entry_form(request, action, target, message="Try again later.", status=429)
        response.headers["Retry-After"] = str(retry_after)
        return response

    if not service.password_slots.acquire(blocking=False):
        response = entry_form(request, action, target, message="Try again shortly.", status=503)
        response.headers["Retry-After"] = "1"
        return response
    try:
        if action == "sign-in":
            with service.connect() as conn:
                snapshot = service.credential_snapshot(conn, email)
            credential = service.authenticate(snapshot, password)
        else:
            credential = service.passwords.hash(password)
    finally:
        service.password_slots.release()

    with service.connect() as conn:
        account = (
            service.lock_authenticated_account(conn, credential, email)
            if action == "sign-in"
            else service.create_account(conn, email, credential)
        )
        if not account:
            return entry_form(request, action, target, message="Unable to complete account entry.", status=422)
        token = service.create_session(conn, account["id"], security.cookie_token(request, session_cookie))
        service.prune_sessions(conn)
    response = RedirectResponse(target, status_code=303)
    response.set_cookie(session_cookie, token, max_age=security.SESSION_SECONDS, **options)
    response.delete_cookie(anonymous_cookie, **options)
    return response


@router.get("/account")
def account_page(request: Request):
    local, _ = security.cookie_policy(request)
    session_cookie, _ = cookie_names(local)
    token = security.cookie_token(request, session_cookie)
    account = None
    if token:
        with service.connect() as conn:
            account = service.current_account(conn, token)
    if not account:
        return RedirectResponse("/sign-in?" + urlencode({"return_to": "/account"}), status_code=303)
    return templates.TemplateResponse(
        request=request, name="account.html",
        context={"account": account, "csrf": security.csrf_token(token, "sign-out")},
    )


@router.post("/sign-out")
def sign_out(request: Request, form: dict = Depends(form_fields)):
    local, options = security.cookie_policy(request)
    session_cookie, _ = cookie_names(local)
    token = security.cookie_token(request, session_cookie)
    if not token:
        return render(request, message="Your session has expired.", sign_in=True, status=401)
    with service.connect() as conn:
        if not service.current_account(conn, token):
            return render(request, message="Your session has expired.", sign_in=True, status=401)
        if not security.valid_csrf(form.get("csrf_token", ""), token, "sign-out"):
            raise HTTPException(403, "Invalid form token. Reload the account page and try again.")
        service.revoke_session(conn, token)
    response = RedirectResponse("/", status_code=303)
    response.delete_cookie(session_cookie, **options)
    return response
