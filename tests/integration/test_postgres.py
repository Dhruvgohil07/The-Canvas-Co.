import os
from pathlib import Path

import psycopg
import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy.exc import DBAPIError

from app.main import app


@pytest.fixture
def migration_config(isolated_database):
    _, schema = isolated_database
    config = Config("alembic.ini")
    config.set_main_option(
        "version_locations", str(Path(__file__).parent / "migrations" / "versions")
    )
    # Supply the URL to Alembic and select the schema on its own connection.
    config.attributes.update(database_url=os.environ["TEST_DATABASE_URL"], schema=schema)
    return config


def test_live_readiness(isolated_database, monkeypatch):
    dsn, _ = isolated_database
    monkeypatch.setenv("DATABASE_URL", dsn)
    with TestClient(app) as client:
        response = client.get("/health/ready")
    assert response.status_code == 200
    assert response.json() == {"status": "ready"}


def test_upgrade_rerun_and_downgrade(isolated_database, migration_config):
    dsn, _ = isolated_database
    command.upgrade(migration_config, "head")
    with psycopg.connect(dsn) as writer:
        writer.execute("INSERT INTO migration_probe VALUES (42)")
    command.upgrade(migration_config, "head")
    with psycopg.connect(dsn) as reader:
        assert reader.execute("SELECT id FROM migration_probe").fetchall() == [(42,)]
        assert reader.execute("SELECT version_num FROM alembic_version").fetchall() == [
            ("test_probe",)
        ]
    command.downgrade(migration_config, "base")
    with psycopg.connect(dsn) as connection:
        assert connection.execute("SELECT to_regclass('migration_probe')").fetchone() == (None,)
        assert connection.execute("SELECT version_num FROM alembic_version").fetchall() == []


def test_failed_revision_rolls_back_in_fresh_schema(isolated_database, migration_config):
    dsn, _ = isolated_database
    with psycopg.connect(dsn) as connection:
        assert connection.execute(
            "SELECT to_regclass('migration_probe'), to_regclass('alembic_version')"
        ).fetchone() == (None, None)
    migration_config.attributes["fail_test_revision"] = True
    with pytest.raises(DBAPIError) as error:
        command.upgrade(migration_config, "head")
    assert isinstance(error.value.orig, psycopg.errors.DivisionByZero)
    with psycopg.connect(dsn) as connection:
        assert connection.execute(
            "SELECT to_regclass('migration_probe'), to_regclass('alembic_version')"
        ).fetchone() == (None, None)
