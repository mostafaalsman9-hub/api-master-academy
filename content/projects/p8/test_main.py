import os, tempfile
os.environ["DB_PATH"] = os.path.join(tempfile.mkdtemp(), "t.db")
from fastapi.testclient import TestClient
from main import app
c = TestClient(app)


def test_subs():
    assert c.post("/subscribe", json={"user": "a", "plan": "gold"}).status_code == 422
    c.post("/subscribe", params={"now": "2026-01-01T00:00:00"}, json={"user": "a", "plan": "pro"})
    assert c.get("/status/a", params={"now": "2026-01-15T00:00:00"}).json()["active"] is True
    assert c.get("/status/a", params={"now": "2026-02-05T00:00:00"}).json()["active"] is False
    assert c.get("/status/nobody").json()["plan"] == "free"
