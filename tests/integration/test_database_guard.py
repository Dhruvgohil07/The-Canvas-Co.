from unittest.mock import Mock

import psycopg
import pytest


@pytest.mark.parametrize(
    ("development_url", "expected_message"),
    [
        (
            "postgresql://developer@localhost/canvas_test",
            "Use a dedicated test database",
        ),
        ("service=development", "DATABASE_URL must name an explicit database"),
        (
            "postgresql://developer@localhost",
            "DATABASE_URL must name an explicit database",
        ),
    ],
)
def test_database_guard_rejects_unsafe_target_before_connecting(
    development_url, expected_message, monkeypatch, request
):
    monkeypatch.setenv("DATABASE_URL", development_url)
    monkeypatch.setenv(
        "TEST_DATABASE_URL", "postgresql://tester@localhost/canvas_test"
    )
    connect = Mock(side_effect=AssertionError("Unsafe database connection attempted"))
    monkeypatch.setattr(psycopg, "connect", connect)

    with pytest.raises(pytest.fail.Exception, match=expected_message):
        request.getfixturevalue("isolated_database")

    connect.assert_not_called()
