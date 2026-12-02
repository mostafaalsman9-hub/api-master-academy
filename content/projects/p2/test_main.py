import os, tempfile
os.environ["DB_PATH"] = os.path.join(tempfile.mkdtemp(), "t.db")
from fastapi.testclient import TestClient
from main import app
c = TestClient(app)


def test_notes():
    a = c.post("/notes", json={"title": "شراء خبز"}).json()
    c.post("/notes", json={"title": "مذاكرة API", "body": "FastAPI", "pinned": True})
    assert c.post("/notes", json={"title": "  "}).status_code == 422
    r = c.get("/notes").json(); assert r[0]["pinned"] is True and len(r) == 2
    assert len(c.get("/notes", params={"q": "خبز"}).json()) == 1
    assert c.patch(f"/notes/{a['id']}", json={"pinned": True}).json()["pinned"] is True
    assert c.patch("/notes/999", json={"title": "x"}).status_code == 404
    assert c.delete(f"/notes/{a['id']}").status_code == 204
    assert c.delete(f"/notes/{a['id']}").status_code == 404
