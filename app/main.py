import os
from pathlib import Path

import psycopg
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.identity.routes import router as identity_router

app_directory = Path(__file__).resolve().parent
app = FastAPI(title="The Canvas Co.")
app.include_router(identity_router)
app.mount("/static", StaticFiles(directory=app_directory / "static"), name="static")
templates = Jinja2Templates(directory=app_directory / "templates")


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse(request=request, name="home.html")


@app.get("/health/ready")
def readiness() -> dict[str, str]:
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise HTTPException(status_code=503, detail="Database is not configured")

    try:
        with psycopg.connect(database_url, connect_timeout=3, autocommit=True) as connection:
            connection.execute("SELECT 1")
    except psycopg.Error:
        raise HTTPException(status_code=503, detail="Database is unavailable") from None

    return {"status": "ready"}
