import os, sqlite3
from typing import Optional
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel

DB = os.environ.get("DB_PATH", "school.db")
app = FastAPI(title="Students API")


def db():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    c.executescript("""CREATE TABLE IF NOT EXISTS students(id INTEGER PRIMARY KEY, name TEXT, grade INTEGER);
    CREATE TABLE IF NOT EXISTS marks(id INTEGER PRIMARY KEY, student_id INTEGER REFERENCES students(id), subject TEXT, score REAL);""")
    return c


class StudentIn(BaseModel):
    name: str
    grade: int


class MarkIn(BaseModel):
    subject: str
    score: float


@app.post("/students", status_code=201)
def add(s: StudentIn):
    with db() as c:
        cur = c.execute("INSERT INTO students(name,grade) VALUES(?,?)", (s.name, s.grade))
        return {"id": cur.lastrowid, **s.model_dump()}


@app.get("/students")
def list_students(grade: Optional[int] = None, page: int = Query(1, ge=1)):
    with db() as c:
        if grade is None:
            rows = c.execute("SELECT * FROM students ORDER BY id LIMIT 20 OFFSET ?", ((page - 1) * 20,))
        else:
            rows = c.execute("SELECT * FROM students WHERE grade=? ORDER BY id LIMIT 20 OFFSET ?", (grade, (page - 1) * 20))
        return [dict(r) for r in rows]


@app.post("/students/{sid}/marks", status_code=201)
def add_mark(sid: int, m: MarkIn):
    if not 0 <= m.score <= 100:
        raise HTTPException(422, "score_out_of_range")
    with db() as c:
        if not c.execute("SELECT 1 FROM students WHERE id=?", (sid,)).fetchone():
            raise HTTPException(404, "student_not_found")
        c.execute("INSERT INTO marks(student_id,subject,score) VALUES(?,?,?)", (sid, m.subject, m.score))
    return {"ok": True}


@app.get("/students/{sid}/report")
def report(sid: int):
    with db() as c:
        s = c.execute("SELECT * FROM students WHERE id=?", (sid,)).fetchone()
        if not s:
            raise HTTPException(404, "student_not_found")
        marks = c.execute("SELECT subject, score FROM marks WHERE student_id=?", (sid,)).fetchall()
    avg = round(sum(m["score"] for m in marks) / len(marks), 2) if marks else None
    return {"student": dict(s), "marks": [dict(m) for m in marks], "average": avg}
