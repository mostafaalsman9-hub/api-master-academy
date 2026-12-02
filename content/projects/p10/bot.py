"""بوت Telegram يعمل بـ Webhook: Telegram يرسل التحديث إلى /webhook ونحن نرد عبر sendMessage."""
import os
import requests
from fastapi import FastAPI, Header, HTTPException, Request

TOKEN = os.environ.get("BOT_TOKEN", "")
SECRET = os.environ.get("WEBHOOK_SECRET", "")
app = FastAPI(title="Telegram Bot")
todos: dict[int, list[str]] = {}


def send_message(chat_id: int, text: str):
    if TOKEN:
        requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage", json={"chat_id": chat_id, "text": text}, timeout=10)


def handle(chat_id: int, text: str) -> str:
    cmd, _, arg = text.strip().partition(" ")
    items = todos.setdefault(chat_id, [])
    if cmd == "/start":
        return "أهلاً! الأوامر: /add نص , /list , /done رقم"
    if cmd == "/add" and arg:
        items.append(arg)
        return f"تمت الإضافة ({len(items)})"
    if cmd == "/list":
        return "\n".join(f"{i}. {t}" for i, t in enumerate(items, 1)) or "القائمة فارغة"
    if cmd == "/done" and arg.isdigit() and 1 <= int(arg) <= len(items):
        return f"أُنجزت: {items.pop(int(arg) - 1)}"
    return "أمر غير مفهوم. جرّب /start"


@app.post("/webhook")
async def webhook(req: Request, x_telegram_bot_api_secret_token: str = Header(None)):
    if not SECRET or x_telegram_bot_api_secret_token != SECRET:
        raise HTTPException(403, "bad_secret")
    update = await req.json()
    msg = update.get("message") or {}
    if "text" in msg:
        send_message(msg["chat"]["id"], handle(msg["chat"]["id"], msg["text"]))
    return {"ok": True}
