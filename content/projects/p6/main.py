import json, time
from fastapi import FastAPI, WebSocket, WebSocketDisconnect

app = FastAPI(title="Chat")


class Hub:
    def __init__(self):
        self.rooms: dict[str, dict[WebSocket, str]] = {}
        self.history: dict[str, list] = {}

    async def join(self, room, ws, name):
        await ws.accept()
        self.rooms.setdefault(room, {})[ws] = name
        for m in self.history.get(room, [])[-20:]:
            await ws.send_text(json.dumps(m))
        await self.send(room, {"type": "system", "text": f"{name} انضم"})

    async def leave(self, room, ws):
        name = self.rooms[room].pop(ws, "؟")
        await self.send(room, {"type": "system", "text": f"{name} غادر"})

    async def send(self, room, msg):
        msg["ts"] = int(time.time())
        self.history.setdefault(room, []).append(msg)
        for ws in list(self.rooms.get(room, {})):
            await ws.send_text(json.dumps(msg))


hub = Hub()


@app.websocket("/ws/{room}")
async def chat(ws: WebSocket, room: str, name: str = "guest"):
    await hub.join(room, ws, name[:20])
    try:
        while True:
            text = (await ws.receive_text()).strip()[:500]
            if text:
                await hub.send(room, {"type": "msg", "from": name[:20], "text": text})
    except WebSocketDisconnect:
        await hub.leave(room, ws)


@app.get("/rooms/{room}/history")
def history(room: str):
    return hub.history.get(room, [])
