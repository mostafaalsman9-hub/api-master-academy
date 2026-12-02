import os
os.environ["WEBHOOK_SECRET"] = "s"
import bot
from fastapi.testclient import TestClient

sent = []
bot.send_message = lambda chat, text: sent.append((chat, text))
c = TestClient(bot.app)


def upd(text):
    return {"message": {"chat": {"id": 7}, "text": text}}


def test_bot():
    h = {"X-Telegram-Bot-Api-Secret-Token": "s"}
    assert c.post("/webhook", json=upd("/start")).status_code == 403
    c.post("/webhook", json=upd("/add اشتري خبز"), headers=h)
    c.post("/webhook", json=upd("/list"), headers=h)
    assert sent[-1] == (7, "1. اشتري خبز")
    c.post("/webhook", json=upd("/done 1"), headers=h)
    assert "أُنجزت" in sent[-1][1]
    c.post("/webhook", json=upd("/list"), headers=h)
    assert sent[-1][1] == "القائمة فارغة"
