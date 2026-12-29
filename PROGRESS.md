# Development progress

## M1-01 — Completed

- PostgreSQL 17.12 returned HTTP 200 from the existing readiness endpoint.
- Alembic applied the test revision in an empty schema, reran the upgrade without duplicate objects, and downgraded to base. A deliberately failing revision rolled back.
- A fresh clone of `e780635` with a new virtual environment passed the documented dependency installation and Alembic upgrade. All ten tests passed on Python 3.14.6, including four smoke tests, three live PostgreSQL tests, and three database guard regression cases. The four smoke tests also passed independently with database configuration unset.
- The two review findings were addressed. The test guard rejects matching or ambiguous development database configurations before opening a connection, and the committed foundation was verified from a clean clone. The integration run left no test schemas behind.
- The Starlette TestClient deprecation warning remains. Python 3.11 compatibility was checked against dependency metadata. Execution on Python 3.11 is unverified.
- M2-01 can enter planning. Decide the sign-in method before implementing credential flows.
