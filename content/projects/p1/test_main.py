import os, tempfile
os.environ["DB_PATH"] = os.path.join(tempfile.mkdtemp(), "t.db")
from fastapi.testclient import TestClient
from main import app

c = TestClient(app)
U = {"name": "Ali", "email": "ali@x.com", "password": "secret1"}


def test_flow():
    r = c.post("/users", json=U); assert r.status_code == 201 and "password" not in r.json()
    uid = r.json()["id"]
    assert c.post("/users", json=U).status_code == 409
    assert c.post("/users", json={**U, "email": "bad"}).status_code == 422
    assert c.get(f"/users/{uid}").json()["name"] == "Ali"
    assert c.post("/login", json=U).status_code == 200
    assert c.post("/login", json={**U, "password": "nope123"}).status_code == 401
    assert len(c.get("/users").json()) == 1
    assert c.delete(f"/users/{uid}").status_code == 204
    assert c.get(f"/users/{uid}").status_code == 404
