import os, sqlite3
from datetime import datetime, timedelta
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

DB = os.environ.get("DB_PATH", "subs.db")
PLANS = {"free": 0, "pro": 30, "year": 365}
app = FastAPI(title="Subscriptions")


def db():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    c.execute("CREATE TABLE IF NOT EXISTS subs(id INTEGER PRIMARY KEY, user TEXT, plan TEXT, start TEXT, end TEXT)")
    return c


class SubIn(BaseModel):
    user: str
    plan: str


def is_active(row, now):
    return row["plan"] == "free" or datetime.fromisoformat(row["start"]) <= now < datetime.fromisoformat(row["end"])


@app.post("/subscribe", status_code=201)
def subscribe(s: SubIn, now: datetime | None = None):
    if s.plan not in PLANS:
        raise HTTPException(422, "unknown_plan")
    now = now or datetime.utcnow()
    end = now + timedelta(days=PLANS[s.plan])
    with db() as c:
        cur = c.execute("INSERT INTO subs(user,plan,start,end) VALUES(?,?,?,?)", (s.user, s.plan, now.isoformat(), end.isoformat()))
    return {"id": cur.lastrowid, "plan": s.plan, "ends": end.isoformat()}


@app.get("/status/{user}")
def status(user: str, now: datetime | None = None):
    now = now or datetime.utcnow()
    with db() as c:
        rows = c.execute("SELECT * FROM subs WHERE user=? ORDER BY id DESC", (user,)).fetchall()
    for r in rows:
        if is_active(r, now):
            return {"user": user, "active": True, "plan": r["plan"]}
    return {"user": user, "active": False, "plan": "free"}
