import os, sqlite3
from typing import Optional
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel

DB = os.environ.get("DB_PATH", "notes.db")
app = FastAPI(title="Notes API")


def db():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    c.execute("CREATE TABLE IF NOT EXISTS notes(id INTEGER PRIMARY KEY, title TEXT, body TEXT, pinned INTEGER DEFAULT 0)")
    return c


class NoteIn(BaseModel):
    title: str
    body: str = ""
    pinned: bool = False


class NotePatch(BaseModel):
    title: Optional[str] = None
    body: Optional[str] = None
    pinned: Optional[bool] = None


def out(r):
    return {"id": r["id"], "title": r["title"], "body": r["body"], "pinned": bool(r["pinned"])}


@app.post("/notes", status_code=201)
def create(n: NoteIn):
    if not n.title.strip():
        raise HTTPException(422, "title_required")
    with db() as c:
        cur = c.execute("INSERT INTO notes(title,body,pinned) VALUES(?,?,?)", (n.title, n.body, int(n.pinned)))
        return out(c.execute("SELECT * FROM notes WHERE id=?", (cur.lastrowid,)).fetchone())


@app.get("/notes")
def search(q: str = "", page: int = Query(1, ge=1), size: int = Query(10, ge=1, le=50)):
    with db() as c:
        rows = c.execute("SELECT * FROM notes WHERE title LIKE ? OR body LIKE ? ORDER BY pinned DESC, id DESC LIMIT ? OFFSET ?",
                         (f"%{q}%", f"%{q}%", size, (page - 1) * size)).fetchall()
    return [out(r) for r in rows]


@app.patch("/notes/{nid}")
def patch(nid: int, p: NotePatch):
    with db() as c:
        r = c.execute("SELECT * FROM notes WHERE id=?", (nid,)).fetchone()
        if not r:
            raise HTTPException(404, "not_found")
        d = dict(r)
        for k, v in p.model_dump(exclude_none=True).items():
            d[k] = int(v) if k == "pinned" else v
        c.execute("UPDATE notes SET title=?, body=?, pinned=? WHERE id=?", (d["title"], d["body"], d["pinned"], nid))
        return out(c.execute("SELECT * FROM notes WHERE id=?", (nid,)).fetchone())


@app.delete("/notes/{nid}", status_code=204)
def delete(nid: int):
    with db() as c:
        if c.execute("DELETE FROM notes WHERE id=?", (nid,)).rowcount == 0:
            raise HTTPException(404, "not_found")
