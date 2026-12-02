import os, tempfile
os.environ["DB_PATH"] = os.path.join(tempfile.mkdtemp(), "t.db")
from fastapi.testclient import TestClient
from main import app
c = TestClient(app)


def test_shop():
    a = c.post("/products", json={"name": "كتاب", "price": 100, "stock": 5}).json()["id"]
    b = c.post("/products", json={"name": "قلم", "price": 10, "stock": 1}).json()["id"]
    assert c.post("/products", json={"name": "x", "price": -1, "stock": 1}).status_code == 422
    r = c.post("/orders", json={"items": [{"product_id": a, "qty": 2}, {"product_id": b, "qty": 1}]})
    assert r.status_code == 201 and r.json()["total"] == 210
    # فشل الطلب لا يخصم المخزون
    assert c.post("/orders", json={"items": [{"product_id": a, "qty": 1}, {"product_id": b, "qty": 1}]}).status_code == 409
    stock = {p["id"]: p["stock"] for p in c.get("/products").json()}
    assert stock == {a: 3, b: 0}
    assert c.post("/orders", json={"items": []}).status_code == 422
    assert c.post("/orders", json={"items": [{"product_id": 99, "qty": 1}]}).status_code == 404
    assert c.post(f"/orders/{r.json()['id']}/pay").json()["status"] == "paid"
    assert c.post(f"/orders/{r.json()['id']}/pay").status_code == 404
