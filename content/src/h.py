"""Tiny helpers to write lessons compactly."""
def P(x): return {"t": "p", "x": x}
def H(x): return {"t": "h", "x": x}
def TIP(x): return {"t": "tip", "x": x}
def WARN(x): return {"t": "warn", "x": x}
def NOTE(x): return {"t": "note", "x": x}
def LIST(*items): return {"t": "list", "items": list(items)}
def TABLE(*rows): return {"t": "table", "rows": [list(r) for r in rows]}
def CODE(x, lang="python", run=False): return {"t": "code", "x": x.strip("\n"), "lang": lang, "run": run}
def Q(q, opts, ans, why, code=""): return {"q": q, "options": opts, "answer": ans, "why": why, "code": code}
def QT(q, text, why, code=""): return {"q": q, "options": [], "text": text, "why": why, "code": code}
def L(id, stage, title, summary, minutes, blocks, quiz): return {"id": id, "stage": stage, "title": title, "summary": summary, "minutes": minutes, "blocks": blocks, "quiz": quiz}
