"""Shared test setup. Uses a throwaway SQLite DB; Redis is not needed (cache fails open).

Admin seed credentials below must match what YOUR init_db seeds.
"""
import os
import sys
import tempfile
from datetime import date, timedelta
from pathlib import Path

import pytest
import redis

BACKEND = os.getenv("TMA_BACKEND", str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, BACKEND)

ADMIN_EMAIL, ADMIN_PASSWORD = "admin@tma.local", "admin123"


@pytest.fixture()
def client():
    from config.settings import Config
    Config.SQLALCHEMY_DATABASE_URI = "sqlite:///" + os.path.join(tempfile.mkdtemp(), "t.db").replace("\\", "/")
    from app import create_app
    from services import cache
    cache._client = redis.Redis(port=1)   # unreachable on purpose, so tests never use your real Redis
    return create_app().test_client()


class Api:
    """Tiny helper so tests read like the user story."""
    def __init__(self, client):
        self.c = client

    def call(self, method, path, token=None, **body):
        headers = {"Authorization": f"Bearer {token}"} if token else {}
        r = getattr(self.c, method)(path, json=body or None, headers=headers)
        return r.status_code, r.get_json()

    def login(self, email, password):
        code, data = self.call("post", "/api/auth/login", email=email, password=password)
        assert code == 200, data
        return data["token"]

    def register_user(self, n):
        self.call("post", "/api/auth/register", name=f"U{n}", email=f"u{n}@x.com", phone="9876543210", password="secret1")
        return self.login(f"u{n}@x.com", "secret1")


@pytest.fixture()
def api(client):
    return Api(client)


@pytest.fixture()
def admin(api):
    return api.login(ADMIN_EMAIL, ADMIN_PASSWORD)


@pytest.fixture()
def open_trek(api, admin):
    """An Open trek with 2 slots, managed by a staff member. Returns (trek_id, staff_token)."""
    api.call("post", "/api/admin/staff", admin, name="Sam", email="s@x.com", phone="9999999999", password="secret1")
    staff_id = api.call("get", "/api/admin/staff", admin)[1][0]["id"]
    _, t = api.call("post", "/api/admin/treks", admin, name="Kedar", location="UK", difficulty="Easy",
                    duration=3, slots=2, start_date=str(date.today() + timedelta(days=10)), end_date=str(date.today() + timedelta(days=12)), staff_id=staff_id)
    for s in ("Approved", "Open"):
        api.call("post", f"/api/admin/treks/{t['id']}/status", admin, status=s)
    return t["id"], api.login("s@x.com", "secret1")
