import json
import uuid

from app import config
from app.security import reset_rate_limits


def H(t):
    return {"Authorization": f"Bearer {t['access_token']}"}


def test_health(client):
    assert client.get("/health").json()["status"] == "ok"


def test_register_login_me(client):
    email = f"a{uuid.uuid4().hex[:6]}@test.dev"
    r = client.post("/auth/register", json={"email": email, "password": "password123", "name": "Ali"})
    assert r.status_code == 201
    assert client.post("/auth/register", json={"email": email, "password": "password123"}).status_code == 409
    assert client.post("/auth/login", json={"email": email, "password": "wrongwrong"}).status_code == 401
    t = client.post("/auth/login", json={"email": email, "password": "password123"}).json()
    me = client.get("/me", headers=H(t)).json()
    assert me["email"] == email and me["role"] == "user"


def test_weak_password_and_bad_email(client):
    assert client.post("/auth/register", json={"email": "x@test.dev", "password": "short"}).status_code == 422
    assert client.post("/auth/register", json={"email": "nope", "password": "password123"}).status_code == 422


def test_protected_needs_token(client):
    assert client.get("/me").status_code == 401
    assert client.get("/me", headers={"Authorization": "Bearer garbage"}).status_code == 401


def test_refresh_rotation(client, user_tokens):
    r = client.post("/auth/refresh", json={"refresh_token": user_tokens["refresh_token"]})
    assert r.status_code == 200
    # old refresh token is revoked after use
    assert client.post("/auth/refresh", json={"refresh_token": user_tokens["refresh_token"]}).status_code == 401
    # access token cannot be used as refresh
    assert client.post("/auth/refresh", json={"refresh_token": user_tokens["access_token"]}).status_code == 401


def test_logout_revokes(client, user_tokens):
    client.post("/auth/logout", json={"refresh_token": user_tokens["refresh_token"]})
    assert client.post("/auth/refresh", json={"refresh_token": user_tokens["refresh_token"]}).status_code == 401


def test_profile_update_and_password_change(client):
    email = f"p{uuid.uuid4().hex[:6]}@test.dev"
    t = client.post("/auth/register", json={"email": email, "password": "password123"}).json()
    assert client.patch("/me", json={"name": "Zed"}, headers=H(t)).json()["name"] == "Zed"
    assert client.patch("/me", json={"password": "newpassword1", "old_password": "bad"}, headers=H(t)).status_code == 403
    assert client.patch("/me", json={"password": "newpassword1", "old_password": "password123"}, headers=H(t)).status_code == 200
    assert client.post("/auth/login", json={"email": email, "password": "newpassword1"}).status_code == 200


def test_password_reset_flow(client, admin_headers):
    email = f"r{uuid.uuid4().hex[:6]}@test.dev"
    client.post("/auth/register", json={"email": email, "password": "password123"})
    r = client.post("/auth/forgot", json={"email": email})
    assert r.json() == {"ok": True, "delivery": "admin"}
    # unknown email gives the same answer
    assert client.post("/auth/forgot", json={"email": "nobody@test.dev"}).json()["ok"] is True
    code = client.get("/admin/reset-code", params={"email": email}, headers=admin_headers).json()["code"]
    assert client.post("/auth/reset", json={"email": email, "code": "000000", "new_password": "freshpass123"}).status_code in (400,)
    assert client.post("/auth/reset", json={"email": email, "code": code, "new_password": "freshpass123"}).status_code == 200
    assert client.post("/auth/login", json={"email": email, "password": "freshpass123"}).status_code == 200
    # code is single use
    assert client.post("/auth/reset", json={"email": email, "code": code, "new_password": "another1234"}).status_code == 400


def test_sync_merge(client, user_tokens):
    a = {"xp": 120, "completedLessons": ["l1", "l2"], "badges": ["first"], "favorites": ["l1"],
         "quizScores": {"l1": 2}, "history": [{"t": 1, "url": "u", "method": "GET"}]}
    r = client.put("/sync", json=a, headers=H(user_tokens))
    assert r.status_code == 200
    b = {"xp": 80, "completedLessons": ["l3"], "badges": [], "favorites": [], "quizScores": {"l1": 3, "l2": 1},
         "lastLesson": "l3", "history": [{"t": 2, "url": "u2", "method": "POST"}]}
    m = client.put("/sync", json=b, headers=H(user_tokens)).json()
    assert m["xp"] == 120
    assert m["completedLessons"] == ["l1", "l2", "l3"]
    assert m["quizScores"] == {"l1": 3, "l2": 1}
    assert [h["t"] for h in m["history"]] == [2, 1]
    assert client.get("/sync", headers=H(user_tokens)).json()["lastLesson"] == "l3"


def test_content_public_and_admin_crud(client, admin_headers, user_tokens):
    v0 = client.get("/content/version").json()["version"]
    item = {"kind": "lesson", "key": "t-lesson-1", "position": 99,
            "data": {"title": "درس تجريبي", "blocks": [{"t": "p", "x": "مرحبا"}]}}
    # normal users cannot manage content
    assert client.post("/admin/content", json=item, headers=H(user_tokens)).status_code == 403
    assert client.post("/admin/content", json=item).status_code == 401
    assert client.post("/admin/content", json=item, headers=admin_headers).status_code == 201
    assert client.post("/admin/content", json=item, headers=admin_headers).status_code == 409
    c = client.get("/content").json()
    assert c["version"] > v0
    assert any(x["id"] == "t-lesson-1" for x in c["content"]["lesson"])
    rows = client.get("/admin/content", params={"kind": "lesson"}, headers=admin_headers).json()
    cid = [r["id"] for r in rows if r["key"] == "t-lesson-1"][0]
    item["data"]["title"] = "معدل"
    assert client.put(f"/admin/content/{cid}", json=item, headers=admin_headers).status_code == 200
    assert [x for x in client.get("/content").json()["content"]["lesson"] if x["id"] == "t-lesson-1"][0]["title"] == "معدل"
    # unpublish hides it
    item["published"] = False
    client.put(f"/admin/content/{cid}", json=item, headers=admin_headers)
    assert not any(x["id"] == "t-lesson-1" for x in client.get("/content").json()["content"].get("lesson", []))
    assert client.delete(f"/admin/content/{cid}", headers=admin_headers).status_code == 200
    assert client.delete(f"/admin/content/{cid}", headers=admin_headers).status_code == 404


def test_admin_users_and_stats(client, admin_headers, user_tokens):
    st = client.get("/admin/stats", headers=admin_headers).json()
    assert st["users"] >= 2 and "content_version" in st
    users = client.get("/admin/users", headers=admin_headers).json()
    me = client.get("/me", headers=H(user_tokens)).json()
    assert client.get("/admin/users", headers=H(user_tokens)).status_code == 403
    assert client.patch(f"/admin/users/{me['id']}", json={"active": False}, headers=admin_headers).status_code == 200
    assert client.get("/me", headers=H(user_tokens)).status_code == 401
    assert client.post("/auth/login", json={"email": me["email"], "password": "password123"}).status_code == 403
    admin_id = [u for u in users if u["email"] == "admin@test.dev"][0]["id"]
    assert client.patch(f"/admin/users/{admin_id}", json={"role": "user"}, headers=admin_headers).status_code == 400
    assert client.delete(f"/admin/users/{me['id']}", headers=admin_headers).status_code == 200


def test_ai_not_configured_and_proxy(client, user_tokens, monkeypatch):
    monkeypatch.setattr(config, "AI_API_KEY", "")
    assert client.get("/ai/status").json()["configured"] is False
    body = {"messages": [{"role": "user", "content": "ما هو API؟"}]}
    assert client.post("/ai/chat", json=body).status_code == 401
    assert client.post("/ai/chat", json=body, headers=H(user_tokens)).status_code == 503

    import httpx
    from app import main

    class R:
        status_code = 200

        def json(self):
            return {"choices": [{"message": {"content": "API هو واجهة"}}]}

    captured = {}

    def fake_post(url, headers=None, json=None, timeout=None):
        captured.update(url=url, headers=headers, json=json)
        return R()

    monkeypatch.setattr(config, "AI_API_KEY", "k-test")
    monkeypatch.setattr(main.httpx, "post", fake_post)
    r = client.post("/ai/chat", json=body, headers=H(user_tokens))
    assert r.status_code == 200 and r.json()["reply"] == "API هو واجهة"
    assert captured["headers"]["Authorization"] == "Bearer k-test"
    assert captured["json"]["messages"][0]["role"] == "system"


def test_rate_limit(client, monkeypatch):
    reset_rate_limits()
    monkeypatch.setattr(config, "AUTH_RATE_LIMIT_PER_MIN", 3)
    codes = [client.post("/auth/login", json={"email": "z@test.dev", "password": "xxxxxxxx"}).status_code for _ in range(5)]
    assert codes[:3] == [401, 401, 401] and codes[3] == 429
    reset_rate_limits()


def test_cors_headers(client):
    r = client.options("/content", headers={"Origin": "http://x.dev", "Access-Control-Request-Method": "GET"})
    assert r.headers.get("access-control-allow-origin") == "*"
