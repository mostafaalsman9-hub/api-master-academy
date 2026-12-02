import os, tempfile
os.environ["DB_PATH"] = os.path.join(tempfile.mkdtemp(), "t.db")
from fastapi.testclient import TestClient
from main import app
c = TestClient(app)


def test_students():
    sid = c.post("/students", json={"name": "منى", "grade": 3}).json()["id"]
    c.post("/students", json={"name": "عمر", "grade": 4})
    assert [s["name"] for s in c.get("/students", params={"grade": 3}).json()] == ["منى"]
    assert c.post(f"/students/{sid}/marks", json={"subject": "math", "score": 90}).status_code == 201
    c.post(f"/students/{sid}/marks", json={"subject": "sci", "score": 80})
    assert c.post(f"/students/{sid}/marks", json={"subject": "x", "score": 101}).status_code == 422
    assert c.post("/students/99/marks", json={"subject": "x", "score": 1}).status_code == 404
    assert c.get(f"/students/{sid}/report").json()["average"] == 85
