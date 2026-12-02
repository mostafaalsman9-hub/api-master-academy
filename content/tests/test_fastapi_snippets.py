# sanity: execute the main FastAPI snippets from s3 with TestClient
import sys; sys.path.insert(0, "" + __import__("os").path.join(__import__("os").path.dirname(__file__), "..", "src") + "")
import s3, re
from fastapi.testclient import TestClient
def code_of(lid, idx=0):
    l = [x for x in s3.LESSON if x["id"] == lid][0]
    return [b["x"] for b in l["blocks"] if b["t"] == "code" and b["lang"] == "python"][idx]
ns = {}; exec(code_of("s3-get"), ns); c = TestClient(ns["app"])
assert c.get("/notes").status_code == 200 and c.get("/notes/abc").status_code == 422 and c.get("/notes/9").status_code == 404 and len(c.get("/notes?limit=1").json()) == 1
ns = {}; exec(code_of("s3-post"), ns); c = TestClient(ns["app"])
r = c.post("/notes", json={"title": "x"}); assert r.status_code == 201 and r.json()["id"] == 1, r.text
assert c.post("/notes", json={"title": ""}).status_code == 422
ns = {}; exec(code_of("s3-validation"), ns); c = TestClient(ns["app"])
assert c.post("/x", json={}).status_code == 404
for lid in ("s3-setup",):
    pass
ns = {}; exec("from fastapi import FastAPI\n" + code_of("s3-docs"), ns); c = TestClient(ns["app"])
assert c.get("/health").json() == {"status": "ok"} and c.get("/openapi.json").status_code == 200
print("fastapi snippets OK")
