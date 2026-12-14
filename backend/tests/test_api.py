"""Runs against a real, throwaway PostgreSQL database given by DATABASE_URL.
It drops all tables, so the database name must end in _test."""
import os

import pytest

os.environ.setdefault("ADMIN_PASSWORD", "test-password-123")
os.environ.setdefault("SECRET_KEY", "test-secret-key-that-is-long-enough-123")

from fastapi.testclient import TestClient

from app.config import settings
from app.db import Base, engine
from app.main import app
from app.routes_admin import login_limit
from app.routes_public import message_limit
from app.security import create_token
from app.seed import seed

assert engine.url.database.endswith("_test"), "Point DATABASE_URL at a database ending in _test"


@pytest.fixture()
def client():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    seed()
    login_limit.hits.clear()
    message_limit.hits.clear()
    return TestClient(app)


@pytest.fixture()
def admin(client):
    token = client.post("/api/auth/login", json={"password": settings.admin_password}).json()["token"]
    return {"Authorization": f"Bearer {token}"}


def test_portfolio_is_public(client):
    data = client.get("/api/portfolio").json()
    assert data["profile"]["headline_back"] == "LEARN"
    assert len(data["projects"]) == 3


@pytest.mark.parametrize("header", [{}, {"Authorization": "Bearer nonsense"},
                                    {"Authorization": f"Bearer {create_token(now=1)}"}])
def test_admin_rejects_missing_bad_and_expired_tokens(client, header):
    assert client.get("/api/admin/messages", headers=header).status_code == 401


def test_wrong_password_is_rate_limited(client):
    codes = [client.post("/api/auth/login", json={"password": "wrong"}).status_code for _ in range(9)]
    assert codes == [401] * 8 + [429]


def test_project_create_update_delete(client, admin):
    body = {"title": "Robotics", "summary": "Built robots.", "link": "https://example.com"}
    created = client.post("/api/admin/projects", json=body, headers=admin)
    assert created.status_code == 201
    url = f"/api/admin/projects/{created.json()['id']}"
    assert client.put(url, json=body | {"title": "Robotics II"}, headers=admin).json()["title"] == "Robotics II"
    assert client.delete(url, headers=admin).status_code == 204
    assert client.delete(url, headers=admin).status_code == 404


def test_script_links_are_refused(client, admin):
    body = {"title": "x", "summary": "y", "link": "javascript:alert(1)"}
    assert client.post("/api/admin/projects", json=body, headers=admin).status_code == 422


def test_profile_update_shows_on_site(client, admin):
    profile = client.get("/api/portfolio").json()["profile"]
    assert client.put("/api/admin/profile", json=profile | {"name": "Aida"}, headers=admin).status_code == 200
    assert client.get("/api/portfolio").json()["profile"]["name"] == "Aida"


def test_contact_message_reaches_admin(client, admin):
    message = {"name": "Parent", "email": "parent@example.com", "body": "Hello, I have a question."}
    assert client.post("/api/messages", json=message).status_code == 201
    assert client.post("/api/messages", json=message | {"website": "spam"}).status_code == 201
    assert client.post("/api/messages", json=message | {"email": "nope"}).status_code == 422
    inbox = client.get("/api/admin/messages", headers=admin).json()
    assert len(inbox) == 1 and inbox[0]["is_read"] is False
    assert client.patch(f"/api/admin/messages/{inbox[0]['id']}/read", headers=admin).json()["is_read"]


def test_upload_checks_file_contents(client, admin, tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "upload_dir", tmp_path)
    fake = {"file": ("a.png", b"<script>", "image/png")}
    assert client.post("/api/admin/uploads", files=fake, headers=admin).status_code == 415
    real = {"file": ("a.png", b"\x89PNG\r\n\x1a\n123", "image/png")}
    assert client.post("/api/admin/uploads", files=real, headers=admin).json()["url"].endswith(".png")
