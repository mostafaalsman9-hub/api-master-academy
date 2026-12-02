import os, sqlite3
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

DB = os.environ.get("DB_PATH", "apps.db")
ADMIN_KEY = os.environ.get("ADMIN_KEY", "")
app = FastAPI(title="Android App Management")


def db():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    c.executescript("""CREATE TABLE IF NOT EXISTS apps(id INTEGER PRIMARY KEY, package TEXT UNIQUE, name TEXT);
    CREATE TABLE IF NOT EXISTS versions(id INTEGER PRIMARY KEY, package TEXT, code INTEGER, name TEXT, apk_url TEXT, notes TEXT, force_update INTEGER DEFAULT 0, downloads INTEGER DEFAULT 0);""")
    return c


def admin(key):
    if not ADMIN_KEY or key != ADMIN_KEY:
        raise HTTPException(401, "admin_only")


class AppIn(BaseModel):
    package: str
    name: str


class VersionIn(BaseModel):
    code: int
    name: str
    apk_url: str
    notes: str = ""
    force_update: bool = False


@app.post("/apps", status_code=201)
def add_app(a: AppIn, x_admin_key: str = Header(None)):
    admin(x_admin_key)
    with db() as c:
        try:
            c.execute("INSERT INTO apps(package,name) VALUES(?,?)", (a.package, a.name))
        except sqlite3.IntegrityError:
            raise HTTPException(409, "exists")
    return a


@app.post("/apps/{package}/versions", status_code=201)
def add_version(package: str, v: VersionIn, x_admin_key: str = Header(None)):
    admin(x_admin_key)
    with db() as c:
        if not c.execute("SELECT 1 FROM apps WHERE package=?", (package,)).fetchone():
            raise HTTPException(404, "app_not_found")
        last = c.execute("SELECT MAX(code) m FROM versions WHERE package=?", (package,)).fetchone()["m"] or 0
        if v.code <= last:
            raise HTTPException(409, "code_must_increase")
        c.execute("INSERT INTO versions(package,code,name,apk_url,notes,force_update) VALUES(?,?,?,?,?,?)",
                  (package, v.code, v.name, v.apk_url, v.notes, int(v.force_update)))
    return {"ok": True}


@app.get("/apps/{package}/update")
def check_update(package: str, current: int = 0):
    """يستدعيها التطبيق عند الفتح: هل يوجد إصدار أحدث؟"""
    with db() as c:
        v = c.execute("SELECT * FROM versions WHERE package=? ORDER BY code DESC LIMIT 1", (package,)).fetchone()
    if not v:
        raise HTTPException(404, "no_versions")
    return {"update": v["code"] > current, "latest_code": v["code"], "name": v["name"], "apk_url": v["apk_url"],
            "notes": v["notes"], "force": bool(v["force_update"]) and v["code"] > current}


@app.post("/apps/{package}/versions/{code}/download")
def count_download(package: str, code: int):
    with db() as c:
        if c.execute("UPDATE versions SET downloads=downloads+1 WHERE package=? AND code=?", (package, code)).rowcount == 0:
            raise HTTPException(404, "not_found")
        return {"downloads": c.execute("SELECT downloads FROM versions WHERE package=? AND code=?", (package, code)).fetchone()[0]}
