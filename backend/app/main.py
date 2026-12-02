import datetime as dt
import hashlib
import json
import logging
import secrets
import smtplib
from email.message import EmailMessage
from pathlib import Path

import httpx
from fastapi import APIRouter, Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from . import config, schemas
from .db import Base, SessionLocal, engine, get_db
from .models import Content, Meta, Progress, RefreshToken, ResetCode, User, now
from .security import (admin_user, auth_rate_limit, current_user, decode_token, hash_password,
                       make_token, rate_limit, verify_password)

log = logging.getLogger("academy")
STATIC = Path(__file__).resolve().parent.parent / "static"
SEED = Path(__file__).resolve().parent.parent / "seed"


def bump_version(db: Session):
    m = db.get(Meta, "content_version")
    if not m:
        m = Meta(k="content_version", v="2")
        db.add(m)
    else:
        m.v = str(int(m.v) + 1)
    db.commit()


def seed_admin(db: Session):
    if config.ADMIN_EMAIL and config.ADMIN_PASSWORD:
        u = db.scalar(select(User).where(User.email == config.ADMIN_EMAIL.lower()))
        if not u:
            db.add(User(email=config.ADMIN_EMAIL.lower(), name="Admin",
                        pw_hash=hash_password(config.ADMIN_PASSWORD), role="admin"))
            db.commit()
        elif u.role != "admin":
            u.role = "admin"
            db.commit()


def seed_content(db: Session):
    """Load content/*.json shipped with the repo the first time (empty content table)."""
    if db.scalar(select(func.count()).select_from(Content)):
        return
    f = SEED / "content.json"
    if not f.exists():
        return
    data = json.loads(f.read_text(encoding="utf-8"))
    for kind, items in data.items():
        for i, it in enumerate(items):
            db.add(Content(kind=kind, key=it["id"], position=i, data=json.dumps(it, ensure_ascii=False)))
    db.commit()
    bump_version(db)


def create_app() -> FastAPI:
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        seed_admin(db)
        seed_content(db)
    app = FastAPI(title="API MASTER ACADEMY", version="1.0.0",
                  description="Backend for the API MASTER ACADEMY Android app")
    app.add_middleware(CORSMiddleware, allow_origins=config.CORS_ORIGINS, allow_methods=["*"],
                       allow_headers=["*"], allow_credentials=False)

    @app.get("/health")
    def health():
        return {"status": "ok", "time": dt.datetime.utcnow().isoformat()}

    # ---------------- auth ----------------
    auth = APIRouter(prefix="/auth", tags=["auth"], dependencies=[Depends(auth_rate_limit)])

    def issue(db: Session, user: User, device: str = "") -> schemas.TokenOut:
        jti = secrets.token_hex(16)
        exp = now() + dt.timedelta(days=config.REFRESH_DAYS)
        db.add(RefreshToken(user_id=user.id, jti=jti, expires_at=exp, device=device))
        db.commit()
        return schemas.TokenOut(
            access_token=make_token(user.id, "access", minutes=config.ACCESS_MINUTES),
            refresh_token=make_token(user.id, "refresh", days=config.REFRESH_DAYS, jti=jti))

    @auth.post("/register", response_model=schemas.TokenOut, status_code=201)
    def register(body: schemas.RegisterIn, db: Session = Depends(get_db)):
        email = body.email.lower()
        if db.scalar(select(User).where(User.email == email)):
            raise HTTPException(409, "email_taken")
        u = User(email=email, name=body.name or email.split("@")[0], pw_hash=hash_password(body.password))
        db.add(u)
        db.commit()
        return issue(db, u)

    @auth.post("/login", response_model=schemas.TokenOut)
    def login(body: schemas.LoginIn, db: Session = Depends(get_db)):
        u = db.scalar(select(User).where(User.email == body.email.lower()))
        if not u or not verify_password(body.password, u.pw_hash):
            raise HTTPException(401, "bad_credentials")
        if not u.active:
            raise HTTPException(403, "account_disabled")
        u.last_login = now()
        db.commit()
        return issue(db, u, body.device)

    @auth.post("/refresh", response_model=schemas.TokenOut)
    def refresh(body: schemas.RefreshIn, db: Session = Depends(get_db)):
        data = decode_token(body.refresh_token, "refresh")
        rt = db.scalar(select(RefreshToken).where(RefreshToken.jti == data["jti"]))
        if not rt or rt.revoked or rt.expires_at < now():
            raise HTTPException(401, "refresh_revoked")
        u = db.get(User, rt.user_id)
        if not u or not u.active:
            raise HTTPException(401, "user_disabled_or_missing")
        rt.revoked = True  # rotation
        db.commit()
        return issue(db, u, rt.device)

    @auth.post("/logout")
    def logout(body: schemas.RefreshIn, db: Session = Depends(get_db)):
        try:
            data = decode_token(body.refresh_token, "refresh")
        except HTTPException:
            return {"ok": True}
        rt = db.scalar(select(RefreshToken).where(RefreshToken.jti == data["jti"]))
        if rt:
            rt.revoked = True
            db.commit()
        return {"ok": True}

    def send_mail(to: str, subject: str, body: str) -> bool:
        if not (config.SMTP_HOST and config.SMTP_FROM):
            return False
        try:
            m = EmailMessage()
            m["From"], m["To"], m["Subject"] = config.SMTP_FROM, to, subject
            m.set_content(body)
            with smtplib.SMTP(config.SMTP_HOST, config.SMTP_PORT, timeout=15) as s:
                s.starttls()
                if config.SMTP_USER:
                    s.login(config.SMTP_USER, config.SMTP_PASS)
                s.send_message(m)
            return True
        except Exception as e:  # pragma: no cover
            log.warning("smtp failed: %s", e)
            return False

    @auth.post("/forgot")
    def forgot(body: schemas.ForgotIn, db: Session = Depends(get_db)):
        u = db.scalar(select(User).where(User.email == body.email.lower()))
        mailed = False
        if u:
            code = f"{secrets.randbelow(1_000_000):06d}"
            db.add(ResetCode(user_id=u.id, code_hash=hashlib.sha256(code.encode()).hexdigest(),
                             expires_at=now() + dt.timedelta(minutes=15)))
            db.commit()
            mailed = send_mail(u.email, "رمز استعادة كلمة المرور - API MASTER ACADEMY",
                               f"رمز الاستعادة: {code}\nصالح 15 دقيقة.")
            if not mailed:
                # no SMTP configured: the admin can read the code via /admin/reset-code
                log.warning("reset code for %s generated, SMTP not configured", u.email)
                u_code_store[u.email] = code
        # same answer whether the email exists or not (no user enumeration)
        return {"ok": True, "delivery": "email" if mailed else "admin"}

    u_code_store: dict[str, str] = {}

    @auth.post("/reset")
    def reset(body: schemas.ResetIn, db: Session = Depends(get_db)):
        u = db.scalar(select(User).where(User.email == body.email.lower()))
        if not u:
            raise HTTPException(400, "invalid_code")
        h = hashlib.sha256(body.code.encode()).hexdigest()
        rc = db.scalar(select(ResetCode).where(ResetCode.user_id == u.id, ResetCode.code_hash == h,
                                               ResetCode.used.is_(False), ResetCode.expires_at > now()))
        if not rc:
            raise HTTPException(400, "invalid_code")
        rc.used = True
        u.pw_hash = hash_password(body.new_password)
        for t in db.scalars(select(RefreshToken).where(RefreshToken.user_id == u.id)):
            t.revoked = True
        db.commit()
        u_code_store.pop(u.email, None)
        return {"ok": True}

    app.include_router(auth)

    # ---------------- profile / sync ----------------
    me = APIRouter(tags=["me"], dependencies=[Depends(rate_limit)])

    @me.get("/me", response_model=schemas.UserOut)
    def get_me(u: User = Depends(current_user)):
        return u

    @me.patch("/me", response_model=schemas.UserOut)
    def patch_me(body: schemas.ProfileIn, u: User = Depends(current_user), db: Session = Depends(get_db)):
        if body.name is not None:
            u.name = body.name
        if body.password:
            if not body.old_password or not verify_password(body.old_password, u.pw_hash):
                raise HTTPException(403, "old_password_wrong")
            u.pw_hash = hash_password(body.password)
        db.commit()
        return u

    @me.delete("/me")
    def delete_me(u: User = Depends(current_user), db: Session = Depends(get_db)):
        db.query(RefreshToken).filter(RefreshToken.user_id == u.id).delete()
        db.query(ResetCode).filter(ResetCode.user_id == u.id).delete()
        db.query(Progress).filter(Progress.user_id == u.id).delete()
        db.delete(u)
        db.commit()
        return {"ok": True}

    def merge(a: dict, b: dict) -> dict:
        """Merge two progress documents without losing anything (union / max)."""
        out = {**a, **b}
        for k in ("completedLessons", "badges", "favorites", "passedQuizzes", "doneProjects", "dailyDone"):
            out[k] = sorted(set(a.get(k, [])) | set(b.get(k, [])))
        out["xp"] = max(int(a.get("xp", 0)), int(b.get("xp", 0)))
        out["streak"] = max(int(a.get("streak", 0)), int(b.get("streak", 0)))
        out["lastLesson"] = b.get("lastLesson") or a.get("lastLesson") or ""
        qa, qb = a.get("quizScores", {}), b.get("quizScores", {})
        out["quizScores"] = {k: max(int(qa.get(k, 0)), int(qb.get(k, 0))) for k in set(qa) | set(qb)}
        ha, hb = a.get("history", []), b.get("history", [])
        seen, hist = set(), []
        for h in sorted(ha + hb, key=lambda x: x.get("t", 0), reverse=True):
            key = (h.get("t"), h.get("url"), h.get("method"))
            if key not in seen:
                seen.add(key)
                hist.append(h)
        out["history"] = hist[:100]
        return out

    @me.put("/sync")
    def sync(body: dict, u: User = Depends(current_user), db: Session = Depends(get_db)):
        if len(json.dumps(body)) > 400_000:
            raise HTTPException(413, "too_large")
        row = db.get(Progress, u.id)
        server = json.loads(row.data) if row else {}
        merged = merge(server, body)
        if row:
            row.data, row.updated_at = json.dumps(merged, ensure_ascii=False), now()
        else:
            db.add(Progress(user_id=u.id, data=json.dumps(merged, ensure_ascii=False)))
        db.commit()
        return merged

    @me.get("/sync")
    def get_sync(u: User = Depends(current_user), db: Session = Depends(get_db)):
        row = db.get(Progress, u.id)
        return json.loads(row.data) if row else {}

    app.include_router(me)

    # ---------------- public content ----------------
    pub = APIRouter(tags=["content"], dependencies=[Depends(rate_limit)])

    def version(db: Session) -> int:
        m = db.get(Meta, "content_version")
        return int(m.v) if m else 1

    @pub.get("/content/version")
    def content_version(db: Session = Depends(get_db)):
        return {"version": version(db)}

    @pub.get("/content")
    def content(db: Session = Depends(get_db)):
        out: dict[str, list] = {}
        rows = db.scalars(select(Content).where(Content.published.is_(True)).order_by(Content.kind, Content.position, Content.id))
        for r in rows:
            out.setdefault(r.kind, []).append(json.loads(r.data))
        return {"version": version(db), "content": out}

    app.include_router(pub)

    # ---------------- AI proxy ----------------
    ai = APIRouter(tags=["ai"], dependencies=[Depends(rate_limit)])
    SYSTEM = ("أنت مساعد برمجي عربي متخصص في تعليم API وBackend وPython وFastAPI وقواعد البيانات. "
              "اشرح خطوة بخطوة بالعربية، وأبقِ المصطلحات الإنجليزية مع شرح معناها، واكتب الأكواد في كتل واضحة.")

    @ai.get("/ai/status")
    def ai_status():
        return {"configured": bool(config.AI_API_KEY), "model": config.AI_MODEL}

    @ai.post("/ai/chat")
    def ai_chat(body: schemas.ChatIn, u: User = Depends(current_user)):
        if not config.AI_API_KEY:
            raise HTTPException(503, "ai_not_configured")
        msgs = [{"role": "system", "content": SYSTEM}] + [m.model_dump() for m in body.messages if m.role != "system"]
        try:
            r = httpx.post(config.AI_BASE_URL.rstrip("/") + "/chat/completions",
                           headers={"Authorization": f"Bearer {config.AI_API_KEY}"},
                           json={"model": config.AI_MODEL, "messages": msgs, "temperature": 0.3, "max_tokens": 1500},
                           timeout=60)
        except httpx.HTTPError:
            raise HTTPException(502, "ai_unreachable")
        if r.status_code != 200:
            raise HTTPException(502, f"ai_provider_error_{r.status_code}")
        try:
            text = r.json()["choices"][0]["message"]["content"]
        except Exception:
            raise HTTPException(502, "ai_bad_response")
        return {"reply": text, "model": config.AI_MODEL}

    app.include_router(ai)

    # ---------------- admin ----------------
    adm = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(rate_limit), Depends(admin_user)])

    @adm.get("/stats")
    def stats(db: Session = Depends(get_db)):
        kinds = dict(db.execute(select(Content.kind, func.count()).group_by(Content.kind)).all())
        week = now() - dt.timedelta(days=7)
        return {
            "users": db.scalar(select(func.count()).select_from(User)),
            "admins": db.scalar(select(func.count()).select_from(User).where(User.role == "admin")),
            "active_7d": db.scalar(select(func.count()).select_from(User).where(User.last_login > week)),
            "synced_profiles": db.scalar(select(func.count()).select_from(Progress)),
            "content": kinds,
            "content_version": version(db),
        }

    @adm.get("/users")
    def users(q: str = "", db: Session = Depends(get_db)):
        s = select(User).order_by(User.id.desc()).limit(200)
        if q:
            s = s.where(User.email.contains(q.lower()))
        return [{"id": x.id, "email": x.email, "name": x.name, "role": x.role, "active": x.active,
                 "created_at": x.created_at.isoformat(), "last_login": x.last_login.isoformat() if x.last_login else None}
                for x in db.scalars(s)]

    @adm.patch("/users/{uid}")
    def patch_user(uid: int, body: schemas.RoleIn, a: User = Depends(admin_user), db: Session = Depends(get_db)):
        u = db.get(User, uid)
        if not u:
            raise HTTPException(404, "not_found")
        if u.id == a.id and (body.role == "user" or body.active is False):
            raise HTTPException(400, "cannot_demote_self")
        if body.role:
            u.role = body.role
        if body.active is not None:
            u.active = body.active
        db.commit()
        return {"ok": True}

    @adm.delete("/users/{uid}")
    def del_user(uid: int, a: User = Depends(admin_user), db: Session = Depends(get_db)):
        u = db.get(User, uid)
        if not u:
            raise HTTPException(404, "not_found")
        if u.id == a.id:
            raise HTTPException(400, "cannot_delete_self")
        db.query(RefreshToken).filter(RefreshToken.user_id == uid).delete()
        db.query(ResetCode).filter(ResetCode.user_id == uid).delete()
        db.query(Progress).filter(Progress.user_id == uid).delete()
        db.delete(u)
        db.commit()
        return {"ok": True}

    @adm.get("/reset-code")
    def reset_code(email: str):
        c = u_code_store.get(email.lower())
        if not c:
            raise HTTPException(404, "no_pending_code")
        return {"email": email.lower(), "code": c}

    @adm.get("/content")
    def a_list(kind: str = "", db: Session = Depends(get_db)):
        s = select(Content).order_by(Content.kind, Content.position, Content.id)
        if kind:
            s = s.where(Content.kind == kind)
        return [{"id": r.id, "kind": r.kind, "key": r.key, "position": r.position, "published": r.published,
                 "title": json.loads(r.data).get("title", ""), "data": json.loads(r.data)} for r in db.scalars(s)]

    @adm.post("/content", status_code=201)
    def a_create(body: schemas.ContentIn, db: Session = Depends(get_db)):
        if db.scalar(select(Content).where(Content.kind == body.kind, Content.key == body.key)):
            raise HTTPException(409, "key_exists")
        data = dict(body.data)
        data["id"] = body.key
        db.add(Content(kind=body.kind, key=body.key, position=body.position,
                       data=json.dumps(data, ensure_ascii=False), published=body.published))
        db.commit()
        bump_version(db)
        return {"ok": True}

    @adm.put("/content/{cid}")
    def a_update(cid: int, body: schemas.ContentIn, db: Session = Depends(get_db)):
        r = db.get(Content, cid)
        if not r:
            raise HTTPException(404, "not_found")
        data = dict(body.data)
        data["id"] = body.key
        r.kind, r.key, r.position, r.published = body.kind, body.key, body.position, body.published
        r.data = json.dumps(data, ensure_ascii=False)
        db.commit()
        bump_version(db)
        return {"ok": True}

    @adm.delete("/content/{cid}")
    def a_delete(cid: int, db: Session = Depends(get_db)):
        r = db.get(Content, cid)
        if not r:
            raise HTTPException(404, "not_found")
        db.delete(r)
        db.commit()
        bump_version(db)
        return {"ok": True}

    app.include_router(adm)

    # ---------------- admin web dashboard ----------------
    @app.get("/admin-ui", include_in_schema=False)
    @app.get("/", include_in_schema=False)
    def admin_ui():
        return FileResponse(STATIC / "admin.html")

    return app


app = create_app()
