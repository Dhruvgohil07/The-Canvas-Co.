# Development progress

## M1-01 — Completed

- PostgreSQL 17.12 returned HTTP 200 from the existing readiness endpoint.
- Alembic applied the test revision in an empty schema, reran the upgrade without duplicate objects, and downgraded to base. A deliberately failing revision rolled back.
- A fresh clone of `e780635` with a new virtual environment passed the documented dependency installation and Alembic upgrade. All ten tests passed on Python 3.14.6, including four smoke tests, three live PostgreSQL tests, and three database guard regression cases. The four smoke tests also passed independently with database configuration unset.
- The two review findings were addressed. The test guard rejects matching or ambiguous development database configurations before opening a connection, and the committed foundation was verified from a clean clone. The integration run left no test schemas behind.
- The Starlette TestClient deprecation warning remains. Python 3.11 compatibility was checked against dependency metadata. Execution on Python 3.11 is unverified.

## M2-01 — Completed

- Archived the approved plan and implemented email/password entry, PostgreSQL sessions, CSRF, throttling, ownership checks, and operator-managed staff grants.
- Ran 12 tests with database and identity settings unset and all 27 tests against the local PostgreSQL 17.12 test instance on Python 3.14.6. No tests were skipped. The identity migration upgraded and downgraded in an isolated schema.
- Verified accessible form labels and native submit controls through response markup. Interactive assistive technology testing and execution on Python 3.11 were outside this run. The pre-existing Starlette TestClient warning remains.
- Seller approval, actual seller access, and buying flows require later tasks. Password recovery and deployment proxy configuration remain pending.
- The initial review findings were addressed. Staff grants and permission checks require an active account with verified email. Password work runs outside database transactions, with four concurrent operations per worker and a credential recheck before session creation. Successful entry prunes up to 100 sessions that expired more than seven days ago.
- The project owner approved the re-review. The final run passed all 30 tests with PostgreSQL and all 12 default tests without database configuration. `pip check` found no broken requirements.
- M2-02 is the next pending task. Its verification delivery and private portfolio storage decisions remain open.
