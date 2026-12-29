import os

import psycopg
from alembic import context
from psycopg.conninfo import conninfo_to_dict
from sqlalchemy import create_engine, pool
from sqlalchemy.exc import OperationalError


def run_migrations():
    attributes = context.config.attributes
    database_url = attributes.get("database_url") or os.getenv("DATABASE_URL", "")
    if not database_url.startswith(("postgresql://", "postgres://")):
        raise SystemExit("Set DATABASE_URL to a PostgreSQL URL with a database name.")
    try:
        connection_settings = conninfo_to_dict(database_url)
    except psycopg.Error:
        raise SystemExit("Invalid PostgreSQL URL in migration configuration.") from None
    if not connection_settings.get("dbname"):
        raise SystemExit("The PostgreSQL migration URL must name a database.")
    connection_settings.setdefault("connect_timeout", "3")

    engine = create_engine(
        "postgresql+psycopg://",
        creator=lambda: psycopg.connect(**connection_settings),
        poolclass=pool.NullPool,
        hide_parameters=True,
    )
    try:
        with engine.connect() as connection:
            schema = attributes.get("schema")
            if schema:
                connection.exec_driver_sql(
                    "SELECT set_config('search_path', %s, false)", (schema,)
                )
                connection.commit()
            context.configure(connection=connection, version_table_schema=schema)
            with context.begin_transaction():
                context.run_migrations()
    except OperationalError:
        raise SystemExit("PostgreSQL migration operation failed.") from None
    finally:
        engine.dispose()


if context.is_offline_mode():
    raise SystemExit("Run migrations against an explicit PostgreSQL database.")
run_migrations()
