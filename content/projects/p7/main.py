import os, pathlib, uuid
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse

UPLOAD_DIR = pathlib.Path(os.environ.get("UPLOAD_DIR", "uploads"))
UPLOAD_DIR.mkdir(exist_ok=True, parents=True)
MAX = int(os.environ.get("MAX_BYTES", 2 * 1024 * 1024))
MAGIC = {b"\xff\xd8\xff": "jpg", b"\x89PNG\r\n\x1a\n": "png", b"%PDF-": "pdf"}
app = FastAPI(title="Uploads")


def kind_of(head: bytes):
    for sig, k in MAGIC.items():
        if head.startswith(sig):
            return k


@app.post("/upload", status_code=201)
async def upload(file: UploadFile = File(...)):
    data = await file.read(MAX + 1)
    if len(data) > MAX:
        raise HTTPException(413, "too_large")
    kind = kind_of(data[:8])
    if not kind:
        raise HTTPException(415, "unsupported_type")
    name = f"{uuid.uuid4().hex}.{kind}"
    (UPLOAD_DIR / name).write_bytes(data)
    return {"name": name, "type": kind, "size": len(data), "url": f"/files/{name}"}


@app.get("/files/{name}")
def get_file(name: str):
    p = UPLOAD_DIR / pathlib.Path(name).name     # يمنع ../
    if not p.is_file():
        raise HTTPException(404, "not_found")
    return FileResponse(p)


@app.delete("/files/{name}", status_code=204)
def delete(name: str):
    p = UPLOAD_DIR / pathlib.Path(name).name
    if not p.is_file():
        raise HTTPException(404, "not_found")
    p.unlink()
