from unittest.mock import patch

import psycopg
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_home_renders_html_and_serves_its_stylesheet():
    response = client.get("/")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert "<h1>The Canvas Co.</h1>" in response.text
    assert "/static/site.css" in response.text
    assert client.get("/static/site.css").headers["content-type"].startswith("text/css")


def test_readiness_requires_database_configuration(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)

    assert client.get("/health/ready").status_code == 503


def test_readiness_checks_the_configured_database(monkeypatch):
    database_url = "postgresql://localhost/canvas_test"
    monkeypatch.setenv("DATABASE_URL", database_url)

    with patch("app.main.psycopg.connect") as connect:
        response = client.get("/health/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ready"}
    connect.assert_called_once_with(database_url, connect_timeout=3, autocommit=True)
    connect.return_value.__enter__.return_value.execute.assert_called_once_with("SELECT 1")


def test_readiness_hides_connection_error_details(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql://localhost/canvas_test")

    with patch("app.main.psycopg.connect", side_effect=psycopg.OperationalError("internal details")):
        response = client.get("/health/ready")

    assert response.status_code == 503
    assert response.json() == {"detail": "Database is unavailable"}
