import os, tempfile
os.environ["DB_PATH"] = os.path.join(tempfile.mkdtemp(), "t.db")
from fastapi.testclient import TestClient
from main import app
c = TestClient(app)


def test_tasks():
    t = c.post("/tasks", json={"title": "A", "due": "2026-12-31"}).json()
    c.post("/tasks", json={"title": "B"})
    assert c.post("/tasks", json={"title": "C", "due": "not-a-date"}).status_code == 422
    assert c.post(f"/tasks/{t['id']}/move/done").json()["status"] == "done"
    assert c.post(f"/tasks/{t['id']}/move/bogus").status_code == 422
    assert c.post("/tasks/99/move/done").status_code == 404
    assert len(c.get("/tasks", params={"status": "done"}).json()) == 1
    assert c.get("/stats").json() == {"todo": 1, "doing": 0, "done": 1}
