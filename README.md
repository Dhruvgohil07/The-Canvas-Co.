# The Canvas Co.

A curated marketplace for original artwork. The project foundation uses FastAPI, Jinja templates, and PostgreSQL through Psycopg.

## Local setup

Use Python 3.11 or later. PostgreSQL is required for the database readiness check. The starter page and automated tests can run independently.

From the repository root in PowerShell, create the environment and install dependencies.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Open the [local homepage](http://127.0.0.1:8000/).

To check PostgreSQL, provision a local database and a database user with permission to connect. Set the connection URL in the PowerShell session that starts Uvicorn. Replace the example credentials, then start or restart Uvicorn.

```powershell
$env:DATABASE_URL = 'postgresql://canvas_user:change-me@127.0.0.1:5432/canvas_co'
```

Open the [database readiness endpoint](http://127.0.0.1:8000/health/ready). It returns HTTP 200 after a successful query and HTTP 503 when PostgreSQL is unconfigured or unreachable. Keep real credentials out of Git. No database schema is required for this check.

## Local account entry

Apply migrations before opening account pages. Set a random CSRF secret in the shell that starts Uvicorn. For local HTTP, explicitly enable loopback mode and disable proxy headers so rate limits use the direct client address.

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
$env:IDENTITY_CSRF_SECRET = .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(32))"
$env:IDENTITY_ALLOW_LOCAL_HTTP = '1'
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --no-proxy-headers
```

Open [local sign-up](http://127.0.0.1:8000/sign-up). Account entry requires HTTPS outside loopback development. Use the same secret across application workers and configure proxy trust explicitly before deploying behind a proxy. Each worker allows up to four concurrent password operations and returns a retryable HTTP 503 when those slots are busy. Password recovery is pending a separate launch decision.

An operator with database access can grant one permission to an active account after its email has been verified. Account signup does not verify email ownership. The verification workflow is scheduled for M2-02. Operators can still revoke permissions from existing accounts whose email is unverified.

```powershell
.\.venv\Scripts\python.exe -m app.identity.staff grant staff@example.com seller_review
.\.venv\Scripts\python.exe -m app.identity.staff revoke staff@example.com seller_review
```

## Checks

Tests use pytest and FastAPI's test client. Test files live under `tests/` and follow the `test_*.py` naming convention. The default smoke suite mocks the database connection.

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m pytest tests/test_main.py::test_home_renders_html_and_serves_its_stylesheet
```

## Migrations and PostgreSQL integration tests

Install the development requirements above, then use the Alembic CLI from the repository root. Set `DATABASE_URL` to the intended local database before running these commands.

```powershell
.\.venv\Scripts\python.exe -m alembic heads
.\.venv\Scripts\python.exe -m alembic upgrade head
```

The first application revision creates identity tables for M2-01. For a new application revision, run `python -m alembic revision -m "describe the change"` with the project virtual environment active and fill in the handwritten upgrade and downgrade. The application does not run migrations at startup. Downgrading the identity revision deletes accounts, sessions, and staff grants.

For integration tests, provision a separate PostgreSQL database and a dedicated login that can create schemas there. Restrict the login's access to other databases and avoid using a superuser. Set `TEST_DATABASE_URL` with that login, host, and database name. If using a shared PostgreSQL server, account for privileges granted to `PUBLIC` when restricting the test login. Use a separate disposable PostgreSQL instance if those grants cannot be controlled.

```powershell
$env:TEST_DATABASE_URL = 'postgresql://canvas_test:change-me@127.0.0.1:5432/canvas_test'
.\.venv\Scripts\python.exe -m pytest -o addopts= tests/integration
.\.venv\Scripts\python.exe -m pytest -o addopts= tests/integration/test_postgres.py::test_live_readiness
```

The explicit integration run requires a working test database. If `DATABASE_URL` is set, it must name an explicit database without a libpq service so pytest can check that the test database has a different name. Each database test creates and removes its own `canvas_test_<random-id>` schema, including its test migration history. If an interrupted run leaves a schema behind, inspect schemas in the dedicated test database and remove only the stale schema after confirming its test run has stopped.

## Repository layout

| Path | Purpose |
| --- | --- |
| `app/main.py` | FastAPI entry point, starter page, and database readiness check |
| `app/identity/` | Account entry, sessions, access checks, and staff provisioning |
| `app/templates/` | Server-rendered Jinja templates |
| `app/static/` | Stylesheets and other public assets |
| `tests/` | Application smoke tests and opt-in PostgreSQL integration tests |
| `migrations/` | Alembic environment and handwritten application revisions |
| `docs/` | [Project overview](docs/PROJECT_OVERVIEW.md), [requirements](docs/REQUIREMENTS.md), and [implementation plan](docs/IMPLEMENTATION_PLAN.md) |
