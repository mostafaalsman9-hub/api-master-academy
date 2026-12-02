import hashlib, hmac, os, sqlite3
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr

DB = os.environ.get("DB_PATH", "users.db")
app = FastAPI(title="Users API")


def db():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    c.execute("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, name TEXT, email TEXT UNIQUE, pw TEXT)")
    return c


def hash_pw(pw: str) -> str:
    salt = os.urandom(8).hex()
    return salt + "$" + hashlib.pbkdf2_hmac("sha256", pw.encode(), salt.encode(), 50_000).hex()


def check_pw(pw: str, stored: str) -> bool:
    salt, h = stored.split("$")
    return hmac.compare_digest(hashlib.pbkdf2_hmac("sha256", pw.encode(), salt.encode(), 50_000).hex(), h)


class UserIn(BaseModel):
    name: str
    email: str
    password: str


def public(r):
    return {"id": r["id"], "name": r["name"], "email": r["email"]}


@app.post("/users", status_code=201)
def create(u: UserIn):
    if "@" not in u.email or len(u.password) < 6:
        raise HTTPException(422, "invalid_input")
    with db() as c:
        try:
            cur = c.execute("INSERT INTO users(name,email,pw) VALUES(?,?,?)", (u.name, u.email, hash_pw(u.password)))
        except sqlite3.IntegrityError:
            raise HTTPException(409, "email_taken")
        return public(c.execute("SELECT * FROM users WHERE id=?", (cur.lastrowid,)).fetchone())


@app.get("/users")
def list_users():
    with db() as c:
        return [public(r) for r in c.execute("SELECT * FROM users ORDER BY id")]


@app.get("/users/{uid}")
def get_user(uid: int):
    with db() as c:
        r = c.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
    if not r:
        raise HTTPException(404, "not_found")
    return public(r)


@app.delete("/users/{uid}", status_code=204)
def delete(uid: int):
    with db() as c:
        if c.execute("DELETE FROM users WHERE id=?", (uid,)).rowcount == 0:
            raise HTTPException(404, "not_found")


@app.post("/login")
def login(u: UserIn):
    with db() as c:
        r = c.execute("SELECT * FROM users WHERE email=?", (u.email,)).fetchone()
    if not r or not check_pw(u.password, r["pw"]):
        raise HTTPException(401, "bad_credentials")
    return {"ok": True, "user": public(r)}
