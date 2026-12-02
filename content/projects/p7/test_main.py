import os, tempfile
os.environ["UPLOAD_DIR"] = tempfile.mkdtemp()
os.environ["MAX_BYTES"] = "1000"
from fastapi.testclient import TestClient
from main import app
c = TestClient(app)
PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 20


def test_upload():
    r = c.post("/upload", files={"file": ("x.png", PNG, "image/png")})
    assert r.status_code == 201 and r.json()["type"] == "png"
    name = r.json()["name"]
    assert c.get(f"/files/{name}").content == PNG
    assert c.post("/upload", files={"file": ("x.png", b"MZ" + b"0" * 20, "image/png")}).status_code == 415
    assert c.post("/upload", files={"file": ("x.png", PNG + b"0" * 2000, "image/png")}).status_code == 413
    assert c.get("/files/..%2Fmain.py").status_code == 404
    assert c.delete(f"/files/{name}").status_code == 204
    assert c.get(f"/files/{name}").status_code == 404
