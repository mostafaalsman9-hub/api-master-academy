import os, tempfile
os.environ["DB_PATH"] = os.path.join(tempfile.mkdtemp(), "t.db")
os.environ["ADMIN_KEY"] = "k"
from fastapi.testclient import TestClient
from main import app
c = TestClient(app)
H = {"X-Admin-Key": "k"}


def test_apps():
    assert c.post("/apps", json={"package": "a.b", "name": "A"}).status_code == 401
    assert c.post("/apps", json={"package": "a.b", "name": "A"}, headers=H).status_code == 201
    assert c.post("/apps", json={"package": "a.b", "name": "A"}, headers=H).status_code == 409
    v = {"code": 2, "name": "1.1", "apk_url": "https://x/a.apk", "force_update": True}
    assert c.post("/apps/a.b/versions", json=v, headers=H).status_code == 201
    assert c.post("/apps/a.b/versions", json={**v, "code": 1}, headers=H).status_code == 409
    assert c.get("/apps/a.b/update", params={"current": 1}).json()["force"] is True
    assert c.get("/apps/a.b/update", params={"current": 2}).json()["update"] is False
    assert c.post("/apps/a.b/versions/2/download").json()["downloads"] == 1
