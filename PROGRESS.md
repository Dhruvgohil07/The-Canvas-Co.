# Development progress

## M1-01 — In Review

- PostgreSQL 17.12 returned HTTP 200 from the existing readiness endpoint.
- Alembic applied the test revision in an empty schema, reran the upgrade without duplicate objects, and downgraded to base. A deliberately failing revision rolled back.
- Three PostgreSQL integration tests and four smoke tests passed on Python 3.14.6. The integration run left no test schemas behind. Missing and matching development database settings were rejected.
- The Starlette TestClient deprecation warning remains. Python 3.11 compatibility was checked against dependency metadata. Execution on Python 3.11 is unverified.
- Independent code review is pending.
