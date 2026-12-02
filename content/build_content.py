"""Builds content.json (assets + backend seed) from content/src/*.py and validates it."""
import importlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

MODULES = ["stages", "s1", "s2", "s3", "s4", "s5", "s6", "s7", "s8", "s9", "s10", "projects", "challenges"]


def load():
    out = {"stage": [], "lesson": [], "project": [], "challenge": [], "question": [], "notification": [], "ad": []}
    for m in MODULES:
        p = ROOT / "src" / f"{m}.py"
        if not p.exists():
            continue
        mod = importlib.import_module(m)
        for kind in out:
            out[kind] += getattr(mod, kind.upper(), [])
    return out


def validate(c):
    errs = []
    stage_ids = {s["id"] for s in c["stage"]}
    seen = set()
    for l in c["lesson"]:
        if l["id"] in seen:
            errs.append(f"dup lesson {l['id']}")
        seen.add(l["id"])
        if l["stage"] not in stage_ids:
            errs.append(f"{l['id']}: unknown stage {l['stage']}")
        if not l.get("blocks"):
            errs.append(f"{l['id']}: no blocks")
        if len(l.get("quiz", [])) < 3:
            errs.append(f"{l['id']}: needs >=3 quiz questions")
        for b in l["blocks"]:
            if b["t"] not in {"p", "h", "code", "tip", "warn", "note", "list", "table"}:
                errs.append(f"{l['id']}: bad block {b['t']}")
        for q in l.get("quiz", []):
            if q.get("options"):
                if not (0 <= q["answer"] < len(q["options"])):
                    errs.append(f"{l['id']}: bad answer index in '{q['q'][:30]}'")
            elif not q.get("text"):
                errs.append(f"{l['id']}: free-text question without text answer")
            if not q.get("why"):
                errs.append(f"{l['id']}: question without explanation")
    for ch in c["challenge"]:
        if not ch.get("expect"):
            errs.append(f"challenge {ch['id']} has no expected output")
    return errs


def check_challenges(c):
    """Run each challenge's reference solution (if given) through runner.py and compare."""
    sys.path.insert(0, str(ROOT.parent / "app" / "src" / "main" / "python"))
    import runner
    bad = []
    for ch in c["challenge"]:
        sol = ch.get("solution")
        if not sol:
            continue
        r = runner.run(sol, "", 5)
        if r["status"] != "ok" or r["stdout"].strip() != ch["expect"].strip():
            bad.append((ch["id"], r))
    return bad


def check_runnable_blocks(c):
    """Every code block marked run=True must execute without error."""
    sys.path.insert(0, str(ROOT.parent / "app" / "src" / "main" / "python"))
    import runner
    bad = []
    for l in c["lesson"]:
        for b in l["blocks"]:
            if b["t"] == "code" and b.get("run"):
                if "urllib" in b["x"] or "requests" in b["x"]:
                    continue  # needs network
                r = runner.run(b["x"], "", 5)
                if r["status"] != "ok":
                    bad.append((l["id"], b["x"][:50], r["error"][-150:]))
    return bad


if __name__ == "__main__":
    c = load()
    errs = validate(c)
    bad = check_challenges(c) + check_runnable_blocks(c)
    for e in errs:
        print("ERR", e)
    for b in bad:
        print("RUNFAIL", b)
    if errs or bad:
        sys.exit(1)
    txt = json.dumps(c, ensure_ascii=False, separators=(",", ":"))
    (ROOT.parent / "app/src/main/assets/content.json").write_text(txt, encoding="utf-8")
    seed = ROOT.parent / "backend/seed"
    seed.mkdir(exist_ok=True)
    (seed / "content.json").write_text(txt, encoding="utf-8")
    print("lessons", len(c["lesson"]), "stages", len(c["stage"]), "projects", len(c["project"]),
          "challenges", len(c["challenge"]), "quiz questions", sum(len(l["quiz"]) for l in c["lesson"]), "bytes", len(txt))
