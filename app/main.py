import html
import os
import secrets
from contextlib import asynccontextmanager
from pathlib import Path
from urllib.parse import urlsplit

from fastapi import Depends, FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse, Response
from fastapi.security import HTTPBasic, HTTPBasicCredentials

from .database import init_db, query

STATIC = Path(__file__).resolve().parent.parent / "static"
MAX_BYTES = 2 * 1024 * 1024


@asynccontextmanager
async def lifespan(_app):
    init_db()
    yield


app = FastAPI(title="Guess My Aura 2027", lifespan=lifespan)
security = HTTPBasic()


def admin(creds: HTTPBasicCredentials = Depends(security)):
    password = os.getenv("ADMIN_PASSWORD")
    ok = bool(password) and secrets.compare_digest(
        creds.password.encode(), password.encode()
    ) and creds.username == "admin"
    if not ok:
        raise HTTPException(401, "Wrong login", {"WWW-Authenticate": "Basic"})


@app.get("/")
def home():
    return FileResponse(STATIC / "index.html")


@app.post("/api/save", status_code=201)
def save(
    photo: UploadFile = File(...),
    aura: str = Form(..., min_length=1, max_length=60),
    points: int = Form(..., ge=-99999, le=9999),
):
    data = photo.file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "Photo is too large")
    if not data.startswith(b"\xff\xd8\xff"):
        raise HTTPException(400, "Photo must be a JPEG")
    query("INSERT INTO entries (photo, aura, points) VALUES (?, ?, ?)", (data, aura, points))
    return {"ok": True}


@app.get("/admin", response_class=HTMLResponse, dependencies=[Depends(admin)])
def gallery():
    rows = query("SELECT id, aura, points, created_at FROM entries ORDER BY id DESC LIMIT 200")
    cards = "".join(
        f'<figure><img src="/admin/photo/{i}" width="200" loading="lazy">'
        f"<figcaption>{html.escape(a)}: {p}<br>{t} UTC</figcaption>"
        f'<form method="post" action="/admin/delete/{i}"><button>Delete</button></form></figure>'
        for i, a, p, t in rows
    )
    return (
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        "<title>Saved auras</title><style>body{font-family:sans-serif;display:flex;"
        "flex-wrap:wrap;gap:16px}</style>" + (cards or "No photos yet.")
    )


@app.get("/admin/photo/{entry_id}", dependencies=[Depends(admin)])
def photo_file(entry_id: int):
    rows = query("SELECT photo FROM entries WHERE id = ?", (entry_id,))
    if not rows:
        raise HTTPException(404)
    return Response(rows[0][0], media_type="image/jpeg")


@app.post("/admin/delete/{entry_id}", dependencies=[Depends(admin)])
def delete(entry_id: int, request: Request):
    origin = request.headers.get("origin")
    if origin and urlsplit(origin).netloc != request.headers.get("host"):
        raise HTTPException(403, "Cross-site request blocked")
    query("DELETE FROM entries WHERE id = ?", (entry_id,))
    return RedirectResponse("/admin", status_code=303)
