# Technology decisions

## Approved MVP stack

| Area | Decision | Rationale |
| --- | --- | --- |
| Backend | FastAPI with Python | The project owner already knows FastAPI, which will make the backend easier to maintain. |
| Database | PostgreSQL | The marketplace needs relational data and transactions for artwork availability, orders, refunds, and seller proceeds. |
| Web pages | Server-rendered pages in the FastAPI application | This keeps the initial project in one application. Add JavaScript where artwork previews and the adaptive questionnaire require it. |

The existing foundation uses Jinja for templates and Psycopg for database connectivity. Django was considered for its built-in admin. With FastAPI, staff screens can be added as their workflows are built. Payment, image storage, and hosting providers remain open.

M1-01 uses Alembic with handwritten PostgreSQL revisions and the Psycopg 3 driver. Migrations run through the CLI. The application continues to use Psycopg directly. Integration tests use a dedicated PostgreSQL database and a disposable schema per test.

M2-01 uses normalized email and Argon2id password hashing for account entry. PostgreSQL stores opaque session token digests and supports immediate revocation. Sessions expire after eight hours and CSRF form tokens expire after 30 minutes. Fixed 15-minute limits allow 10 sign-in attempts per email, 30 per client IP, and 10 sign-up attempts per client IP. Staff permissions are provisioned individually through an operator command. Password recovery and public deployment proxy settings remain open.

Staff grants require an active account with verified email. Password work runs outside database transactions with up to four concurrent operations per worker. Successful account entry removes up to 100 sessions whose expiry is more than seven days old.

## Project sequence

0. Initialization — `AGENTS.md`
1. Project discovery — `PROJECT_OVERVIEW.md`
2. Requirements — `REQUIREMENTS.md`
3. Technology selection — `DECISIONS.md`
4. Architecture — `ARCHITECTURE.md`
5. Database design — `DATABASE.md`
6. API design — `API.md`
7. Planning — `TASKS.md`
8. Development — `PROGRESS.md` and source code
9. Deployment — `DEPLOYMENT.md`

Phase 8 is underway. M1-01 verified the PostgreSQL foundation and migration workflow. Application revisions will accompany the workflows that use them.
