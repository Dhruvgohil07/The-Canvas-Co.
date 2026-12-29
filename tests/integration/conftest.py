import os
from uuid import uuid4

import psycopg
import pytest
from psycopg import sql
from psycopg.conninfo import conninfo_to_dict, make_conninfo


@pytest.fixture
def isolated_database():
    url = os.getenv("TEST_DATABASE_URL", "")
    dev_url = os.getenv("DATABASE_URL")
    if not url.startswith(("postgresql://", "postgres://")):
        pytest.fail("Set TEST_DATABASE_URL to a dedicated PostgreSQL URL.", pytrace=False)
    try:
        settings = conninfo_to_dict(url)
        dev_settings = conninfo_to_dict(dev_url) if dev_url else {}
    except psycopg.Error:
        pytest.fail("Invalid PostgreSQL connection configuration.", pytrace=False)
    if dev_url and (not dev_settings.get("dbname") or "service" in dev_settings):
        pytest.fail(
            "DATABASE_URL must name an explicit database without a libpq service "
            "when running integration tests.",
            pytrace=False,
        )
    database = settings.get("dbname")
    host = settings.get("host")
    if (
        not database or not host or not settings.get("user") or "," in host
        or database == dev_settings.get("dbname")
        or database in {"postgres", "template0", "template1"}
        or {"service", "hostaddr", "options"} & settings.keys()
    ):
        pytest.fail("Use a dedicated test database with an explicit host, user and database.", pytrace=False)
    schema = f"canvas_test_{uuid4().hex}"
    admin = None
    try:
        admin = psycopg.connect(url, autocommit=True, connect_timeout=3)
        admin.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(schema)))
    except psycopg.Error:
        if admin is not None:
            admin.close()
        pytest.fail("Cannot connect to the test database or create an isolated schema.", pytrace=False)
    try:
        yield make_conninfo(url, options=f"-c search_path={schema}"), schema
    finally:
        with admin:
            admin.execute(sql.SQL("DROP SCHEMA {} CASCADE").format(sql.Identifier(schema)))
