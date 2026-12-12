import asyncio
import hashlib
import os
import secrets
from contextlib import asynccontextmanager, suppress
from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit

from fastapi import APIRouter, Depends, FastAPI, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from pydantic import AwareDatetime, BaseModel

from publisher.publishers import instagram_credentials_status, publisher_for
from publisher.queue import PublicationQueue

ROOT = Path(__file__).resolve().parent
LIVE = os.getenv("REELS_LIVE") == "1"
PASSWORD = os.getenv("REELS_ADMIN_PASSWORD", "")
BASE = os.getenv("REELS_PUBLIC_BASE_URL", "").rstrip("/")
DATA = ROOT / "data" / ("live" if LIVE else "demo")
queue = PublicationQueue(DATA / "queue.sqlite")
if LIVE and (len(PASSWORD) < 16 or not BASE.startswith("https://")):
    raise RuntimeError("Set REELS_ADMIN_PASSWORD (16+ characters) and HTTPS REELS_PUBLIC_BASE_URL")


def connected(platform):
    if not LIVE:
        return True
    if platform == "youtube":
        return Path(os.getenv("REELS_YOUTUBE_TOKEN_FILE", "secrets/youtube-token.json")).is_file()
    return instagram_credentials_status()["authValid"]


def publish_one():
    item = queue.claim_due()
    if not item:
        return False
    try:
        if not Path(item["video_path"]).is_file():
            raise FileNotFoundError
        publisher = publisher_for(item["platform"], dry_run=not LIVE)
        remote_id, url = publisher.publish(item)
    except Exception as error:
        # A timeout can occur after the platform accepted the upload.
        queue.fail(item["id"], type(error).__name__ + " · Проверьте канал перед повтором")
    else:
        queue.complete(item["id"], remote_id, url, simulated=not LIVE)
    return True


async def worker():
    while True:
        if not await asyncio.to_thread(publish_one):
            await asyncio.sleep(5)


@asynccontextmanager
async def lifespan(app):
    queue.initialize()
    task = asyncio.create_task(worker())
    try:
        yield
    finally:
        task.cancel()
        with suppress(asyncio.CancelledError):
            await task


app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)


def admin(request: Request, credentials: HTTPBasicCredentials | None = Depends(HTTPBasic(auto_error=False))):
    local = request.url.hostname in ("localhost", "127.0.0.1") and request.client.host in ("127.0.0.1", "::1")
    if not PASSWORD:
        if not local or LIVE or BASE:
            raise HTTPException(403)
    elif not credentials or credentials.username != "admin" or not secrets.compare_digest(
        credentials.password.encode(), PASSWORD.encode()
    ):
        raise HTTPException(401, headers={"WWW-Authenticate": 'Basic realm="Reels"'})
    if BASE and request.url.netloc != urlsplit(BASE).netloc:
        raise HTTPException(403)
    if request.method == "POST" and request.headers.get("origin") != (BASE or str(request.base_url).rstrip("/")):
        raise HTTPException(403)


panel = APIRouter(dependencies=[Depends(admin)])
API = "/api/admin/publications"


@panel.get("/")
@panel.get("/admin")
@panel.get("/admin/content")
def home():
    return FileResponse(ROOT / "web/index.html", headers={"Cache-Control": "no-store"})


@panel.get("/admin.js")
def script():
    return FileResponse(ROOT / "web/admin.js", media_type="application/javascript")


@panel.get("/admin.css")
def styles():
    return FileResponse(ROOT / "web/admin.css")


@panel.get(API)
def listing():
    items = queue.list_items()
    for item in items:
        for key in ("video_path", "media_token", "idempotency_key"):
            item.pop(key)
    return dict(items=items, dryRun=not LIVE, instagramConfigured=connected("instagram"),
                youtubeConfigured=connected("youtube"))


@panel.post(API, status_code=201)
def upload(video: UploadFile, platform: Literal["youtube", "instagram"] = Form(),
           publishAt: AwareDatetime = Form(), title: str = Form("", max_length=100),
           description: str = Form("", max_length=5000), tags: str = Form("", max_length=800)):
    if not connected(platform):
        raise HTTPException(409, "Сначала подключите аккаунт")
    if platform == "youtube" and not title.strip():
        raise HTTPException(400, "Нужен заголовок")
    if platform == "instagram" and len(description) > 2200:
        raise HTTPException(400, "Сократите подпись до 2200 символов")
    if not video.size or video.size > 100 * 1024**2 or video.file.read(12)[4:8] != b"ftyp":
        raise HTTPException(400, "Выберите MP4 до 100 МБ")
    video.file.seek(0)
    digest = hashlib.sha256()
    temp = DATA / secrets.token_hex(18)
    try:
        with temp.open("xb") as out:
            while chunk := video.file.read(1024**2):
                digest.update(chunk)
                out.write(chunk)
        path = DATA / (digest.hexdigest() + ".mp4")
        if not path.exists():
            temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)
    job = queue.enqueue(platform=platform, video_path=str(path), publish_at=publishAt,
                        title=title.strip(), description=description,
                        tags=[tag.strip()[:60] for tag in tags.split(",") if tag.strip()][:20])
    return {"id": job}


class Schedule(BaseModel):
    publishAt: AwareDatetime


@panel.post(API + "/{job}/reschedule")
def reschedule(job: int, payload: Schedule):
    if not queue.reschedule(job, payload.publishAt):
        raise HTTPException(409, "Перенос недоступен")
    return {"ok": True}


@panel.post(API + "/{job}/retry")
def retry(job: int):
    if not queue.retry(job):
        raise HTTPException(409)
    return {"ok": True}


@panel.get(API + "/{job}/video")
def download(job: int):
    item = queue.get_item(job)
    if not item:
        raise HTTPException(404)
    return FileResponse(item["video_path"], filename=f"reel-{job}.mp4")


@app.api_route("/publisher-media/{token}.mp4", methods=["GET", "HEAD"])
def media(token: str):
    path = queue.find_media(token) if LIVE else None
    if not path:
        raise HTTPException(404)
    return FileResponse(path, media_type="video/mp4")


app.include_router(panel)
