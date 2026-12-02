import os
import sys
import tempfile

_tmp = tempfile.mkdtemp()
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp}/t.db"
os.environ["ADMIN_EMAIL"] = "admin@test.dev"
os.environ["ADMIN_PASSWORD"] = "adminpass123"
os.environ["AUTH_RATE_LIMIT_PER_MIN"] = "1000"
os.environ["RATE_LIMIT_PER_MIN"] = "10000"
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="session")
def client():
    return TestClient(app)


def _tok(client, email, pw, reg=True):
    if reg:
        r = client.post("/auth/register", json={"email": email, "password": pw, "name": "T"})
        assert r.status_code == 201, r.text
        return r.json()
    r = client.post("/auth/login", json={"email": email, "password": pw})
    assert r.status_code == 200, r.text
    return r.json()


@pytest.fixture()
def user_tokens(client):
    import uuid
    return _tok(client, f"u{uuid.uuid4().hex[:8]}@test.dev", "password123")


@pytest.fixture(scope="session")
def admin_headers(client):
    t = _tok(client, "admin@test.dev", "adminpass123", reg=False)
    return {"Authorization": f"Bearer {t['access_token']}"}
