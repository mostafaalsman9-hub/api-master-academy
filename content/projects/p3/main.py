import os, sqlite3
from datetime import date
from typing import Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

DB = os.environ.get("DB_PATH", "tasks.db")
app = FastAPI(title="Tasks API")
STATUS = {"todo", "doing", "done"}


def db():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    c.execute("CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY, title TEXT, status TEXT DEFAULT 'todo', due TEXT)")
    return c


class TaskIn(BaseModel):
    title: str
    due: Optional[date] = None


@app.post("/tasks", status_code=201)
def add(t: TaskIn):
    with db() as c:
        cur = c.execute("INSERT INTO tasks(title,due) VALUES(?,?)", (t.title, t.due.isoformat() if t.due else None))
        return dict(c.execute("SELECT * FROM tasks WHERE id=?", (cur.lastrowid,)).fetchone())


@app.get("/tasks")
def list_tasks(status: Optional[str] = None):
    if status and status not in STATUS:
        raise HTTPException(422, "bad_status")
    with db() as c:
        q, a = ("SELECT * FROM tasks WHERE status=? ORDER BY id", (status,)) if status else ("SELECT * FROM tasks ORDER BY id", ())
        return [dict(r) for r in c.execute(q, a)]


@app.post("/tasks/{tid}/move/{status}")
def move(tid: int, status: str):
    if status not in STATUS:
        raise HTTPException(422, "bad_status")
    with db() as c:
        if c.execute("UPDATE tasks SET status=? WHERE id=?", (status, tid)).rowcount == 0:
            raise HTTPException(404, "not_found")
        return dict(c.execute("SELECT * FROM tasks WHERE id=?", (tid,)).fetchone())


@app.get("/stats")
def stats():
    with db() as c:
        rows = c.execute("SELECT status, COUNT(*) n FROM tasks GROUP BY status").fetchall()
    d = {s: 0 for s in STATUS}
    d.update({r["status"]: r["n"] for r in rows})
    return d
