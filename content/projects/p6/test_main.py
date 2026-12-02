import json
from fastapi.testclient import TestClient
from main import app
c = TestClient(app)


def test_chat():
    with c.websocket_connect("/ws/r1?name=ali") as a:
        assert "ali" in json.loads(a.receive_text())["text"]
        with c.websocket_connect("/ws/r1?name=mona") as b:
            for _ in range(2):          # history of join(ali) + own join
                b.receive_text()
            a.receive_text()            # mona joined
            a.send_text("hello")
            assert json.loads(a.receive_text())["text"] == "hello"
            m = json.loads(b.receive_text())
            assert m["from"] == "ali" and m["text"] == "hello"
    assert any(x["type"] == "msg" for x in c.get("/rooms/r1/history").json())
