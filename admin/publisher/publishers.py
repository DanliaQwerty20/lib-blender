from __future__ import annotations

import json
import os
import secrets
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlencode
from urllib.request import Request, urlopen


def instagram_credentials_path() -> Path:
    return Path(os.getenv("REELS_INSTAGRAM_CREDENTIALS_FILE", "secrets/instagram.json"))


def load_instagram_credentials() -> dict[str, str]:
    credentials_file = instagram_credentials_path()
    if not credentials_file.is_file():
        return {}
    raw = json.loads(credentials_file.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        return {}
    return {str(key): str(value) for key, value in raw.items()}


def save_instagram_credentials(credentials: dict[str, object]) -> None:
    credentials_file = instagram_credentials_path()
    credentials_file.parent.mkdir(parents=True, exist_ok=True)
    temporary = credentials_file.with_suffix(".tmp")
    temporary.write_text(json.dumps(credentials, ensure_ascii=False), encoding="utf-8")
    temporary.chmod(0o600)
    temporary.replace(credentials_file)
    credentials_file.chmod(0o600)


def youtube_credentials_status(*, force_refresh: bool = False) -> dict[str, object]:
    """Return a sanitized token status and optionally force an OAuth refresh."""
    from google.auth.transport.requests import Request as GoogleRequest
    from google.oauth2.credentials import Credentials

    token_file = Path(os.getenv("REELS_YOUTUBE_TOKEN_FILE", "secrets/youtube-token.json"))
    configured = token_file.is_file() or bool(os.getenv("REELS_YOUTUBE_REFRESH_TOKEN"))
    if not configured:
        return {
            "configured": False,
            "authValid": False,
            "authError": "YouTube не подключён",
            "refreshAvailable": False,
            "expiresAt": "",
        }
    try:
        if token_file.is_file():
            credentials = Credentials.from_authorized_user_file(
                token_file,
                scopes=["https://www.googleapis.com/auth/youtube.upload"],
            )
        else:
            credentials = Credentials(
                token=None,
                refresh_token=os.environ["REELS_YOUTUBE_REFRESH_TOKEN"],
                token_uri="https://oauth2.googleapis.com/token",
                client_id=os.environ["REELS_YOUTUBE_CLIENT_ID"],
                client_secret=os.environ["REELS_YOUTUBE_CLIENT_SECRET"],
                scopes=["https://www.googleapis.com/auth/youtube.upload"],
            )
        if force_refresh or not credentials.valid:
            credentials.refresh(GoogleRequest())
        expiry = credentials.expiry
        if expiry is not None and expiry.tzinfo is None:
            expiry = expiry.replace(tzinfo=timezone.utc)
        return {
            "configured": True,
            "authValid": bool(credentials.valid),
            "authError": "",
            "refreshAvailable": bool(credentials.refresh_token),
            "expiresAt": expiry.astimezone(timezone.utc).isoformat() if expiry else "",
            "checkedAt": datetime.now(timezone.utc).isoformat(),
        }
    except Exception as error:
        return {
            "configured": True,
            "authValid": False,
            "authError": f"{type(error).__name__}: {str(error)[:180]}",
            "refreshAvailable": True,
            "expiresAt": "",
            "checkedAt": datetime.now(timezone.utc).isoformat(),
        }


def instagram_credentials_status() -> dict[str, object]:
    """Return expiry metadata without exposing the Instagram access token."""
    saved = load_instagram_credentials()
    configured = bool(saved.get("access_token") and saved.get("user_id"))
    expires_at = saved.get("expires_at", "")
    days_remaining: int | None = None
    auth_valid = configured
    if expires_at:
        try:
            expiry = datetime.fromisoformat(expires_at.replace("Z", "+00:00"))
            days_remaining = max(0, int((expiry - datetime.now(timezone.utc)).total_seconds() // 86400))
            auth_valid = configured and expiry > datetime.now(timezone.utc)
        except ValueError:
            auth_valid = False
    return {
        "configured": configured,
        "authValid": auth_valid,
        "expiresAt": expires_at,
        "daysRemaining": days_remaining,
        "refreshDue": bool(configured and (days_remaining is None or days_remaining <= 14)),
        "refreshedAt": saved.get("refreshed_at", ""),
    }


def instagram_oauth_url(state: str) -> str:
    app_id = os.getenv("REELS_INSTAGRAM_APP_ID", "").strip()
    redirect_uri = os.getenv("REELS_INSTAGRAM_REDIRECT_URI", "").strip()
    if not app_id or not redirect_uri:
        raise RuntimeError("Instagram OAuth is not configured")
    return "https://www.instagram.com/oauth/authorize?" + urlencode(
        {
            "client_id": app_id,
            "redirect_uri": redirect_uri,
            "response_type": "code",
            "scope": "instagram_business_basic,instagram_business_content_publishing",
            "state": state,
        }
    )


def _json_request(request: Request, *, timeout: int = 60) -> dict[str, Any]:
    with urlopen(request, timeout=timeout) as response:
        result = json.load(response)
    if not isinstance(result, dict):
        raise RuntimeError("Instagram returned an invalid response")
    if "error" in result:
        error = result["error"]
        if isinstance(error, dict):
            raise RuntimeError(str(error.get("message", "Instagram API error")))
        raise RuntimeError(str(error))
    return result


def exchange_instagram_code(code: str) -> dict[str, str]:
    app_id = os.getenv("REELS_INSTAGRAM_APP_ID", "").strip()
    app_secret = os.getenv("REELS_INSTAGRAM_APP_SECRET", "").strip()
    redirect_uri = os.getenv("REELS_INSTAGRAM_REDIRECT_URI", "").strip()
    if not app_id or not app_secret or not redirect_uri:
        raise RuntimeError("Instagram OAuth is not configured")

    short_lived = _json_request(
        Request(
            "https://api.instagram.com/oauth/access_token",
            data=urlencode(
                {
                    "client_id": app_id,
                    "client_secret": app_secret,
                    "grant_type": "authorization_code",
                    "redirect_uri": redirect_uri,
                    "code": code,
                }
            ).encode(),
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            method="POST",
        )
    )
    if "data" in short_lived:
        data = short_lived.get("data")
        if not isinstance(data, list) or len(data) != 1 or not isinstance(data[0], dict):
            raise RuntimeError("Instagram returned an ambiguous authorization response")
        short_lived = data[0]
    short_token = str(short_lived.get("access_token", ""))
    if not short_token:
        raise RuntimeError("Instagram did not return an access token")

    long_lived = _json_request(
        Request(
            "https://graph.instagram.com/access_token?"
            + urlencode(
                {
                    "grant_type": "ig_exchange_token",
                    "client_secret": app_secret,
                    "access_token": short_token,
                }
            )
        )
    )
    access_token = str(long_lived.get("access_token", ""))
    expires_in = int(long_lived.get("expires_in", 60 * 24 * 60 * 60))
    if not access_token:
        raise RuntimeError("Instagram did not return a long-lived access token")

    version = os.getenv("REELS_INSTAGRAM_GRAPH_VERSION", "v25.0")
    profile = _json_request(
        Request(
            f"https://graph.instagram.com/{version}/me?"
            + urlencode(
                {
                    "fields": "id,username,account_type",
                    "access_token": access_token,
                }
            )
        )
    )
    user_id = str(profile.get("id", short_lived.get("user_id", "")))
    if not user_id:
        raise RuntimeError("Instagram did not return the professional account ID")
    now = datetime.now(timezone.utc)
    saved: dict[str, object] = {
        "access_token": access_token,
        "user_id": user_id,
        "username": str(profile.get("username", "")),
        "account_type": str(profile.get("account_type", "")),
        "graph_version": version,
        "api_host": "graph.instagram.com",
        "connected_at": now.isoformat(),
        "expires_at": (now + timedelta(seconds=expires_in)).isoformat(),
        "token_id": secrets.token_hex(8),
    }
    save_instagram_credentials(saved)
    return {
        "user_id": user_id,
        "username": str(profile.get("username", "")),
        "account_type": str(profile.get("account_type", "")),
    }


def refresh_instagram_credentials_if_needed(
    saved: dict[str, str], *, force: bool = False
) -> dict[str, str]:
    access_token = saved.get("access_token", "")
    expires_at = saved.get("expires_at", "")
    if not access_token or not expires_at:
        return saved
    try:
        expiry = datetime.fromisoformat(expires_at.replace("Z", "+00:00"))
    except ValueError:
        return saved
    now = datetime.now(timezone.utc)
    if not force and expiry > now + timedelta(days=14):
        return saved

    refreshed = _json_request(
        Request(
            "https://graph.instagram.com/refresh_access_token?"
            + urlencode(
                {
                    "grant_type": "ig_refresh_token",
                    "access_token": access_token,
                }
            )
        )
    )
    new_token = str(refreshed.get("access_token", ""))
    if not new_token:
        raise RuntimeError("Instagram did not refresh the access token")
    expires_in = int(refreshed.get("expires_in", 60 * 24 * 60 * 60))
    updated: dict[str, object] = {
        **saved,
        "access_token": new_token,
        "expires_at": (now + timedelta(seconds=expires_in)).isoformat(),
        "refreshed_at": now.isoformat(),
    }
    save_instagram_credentials(updated)
    return {str(key): str(value) for key, value in updated.items()}


class DryRunPublisher:
    def publish(self, item: dict[str, Any]) -> tuple[str, str]:
        return f"dry-run-{item['id']}", ""


def execute_resumable_upload(request: Any) -> dict[str, Any]:
    """Upload a video in resumable chunks and retry transient network errors."""
    response: dict[str, Any] | None = None
    while response is None:
        _, response = request.next_chunk(num_retries=5)
    return response


class YouTubePublisher:
    def __init__(self) -> None:
        from google.oauth2.credentials import Credentials
        from googleapiclient.discovery import build

        token_file = Path(os.getenv("REELS_YOUTUBE_TOKEN_FILE", "secrets/youtube-token.json"))
        if token_file.is_file():
            credentials = Credentials.from_authorized_user_file(
                token_file,
                scopes=["https://www.googleapis.com/auth/youtube.upload"],
            )
        else:
            credentials = Credentials(
                token=None,
                refresh_token=os.environ["REELS_YOUTUBE_REFRESH_TOKEN"],
                token_uri="https://oauth2.googleapis.com/token",
                client_id=os.environ["REELS_YOUTUBE_CLIENT_ID"],
                client_secret=os.environ["REELS_YOUTUBE_CLIENT_SECRET"],
                scopes=["https://www.googleapis.com/auth/youtube.upload"],
            )
        self.service = build("youtube", "v3", credentials=credentials, cache_discovery=False)

    def publish(self, item: dict[str, Any]) -> tuple[str, str]:
        from googleapiclient.http import MediaFileUpload

        body = {
            "snippet": {
                "title": item["title"],
                "description": item["description"],
                "tags": json.loads(item["tags_json"]),
                "categoryId": "22",
                "defaultLanguage": "ru",
            },
            "status": {
                "privacyStatus": "public",
                "selfDeclaredMadeForKids": False,
                "containsSyntheticMedia": True,
            },
        }
        request = self.service.videos().insert(
            part="snippet,status",
            body=body,
            notifySubscribers=False,
            media_body=MediaFileUpload(item["video_path"], mimetype="video/mp4", resumable=True),
        )
        response = execute_resumable_upload(request)
        video_id = str(response["id"])
        return video_id, f"https://youtube.com/shorts/{video_id}"


class InstagramPublisher:
    def __init__(self) -> None:
        saved = refresh_instagram_credentials_if_needed(load_instagram_credentials())
        self.access_token = saved.get("access_token") or os.environ["REELS_INSTAGRAM_ACCESS_TOKEN"]
        self.user_id = saved.get("user_id") or os.environ["REELS_INSTAGRAM_USER_ID"]
        version = saved.get("graph_version") or os.getenv("REELS_INSTAGRAM_GRAPH_VERSION", "v25.0")
        host = saved.get("api_host") or os.getenv("REELS_INSTAGRAM_GRAPH_HOST", "graph.instagram.com")
        self.base = f"https://{host}/{version}"
        self.public_base_url = os.environ["REELS_PUBLIC_BASE_URL"].rstrip("/")

    def request(self, path: str, params: dict[str, object], *, post: bool = True) -> dict[str, Any]:
        payload = {**params, "access_token": self.access_token}
        if post:
            request = Request(
                f"{self.base}/{path}",
                data=urlencode(payload).encode(),
                headers={"Content-Type": "application/x-www-form-urlencoded"},
                method="POST",
            )
        else:
            request = Request(f"{self.base}/{path}?{urlencode(payload)}")
        with urlopen(request, timeout=60) as response:
            result = json.load(response)
        if "error" in result:
            raise RuntimeError(str(result["error"].get("message", "Instagram API error")))
        return result

    def publish(self, item: dict[str, Any]) -> tuple[str, str]:
        video_url = f"{self.public_base_url}/publisher-media/{item['media_token']}.mp4"
        created = self.request(
            f"{self.user_id}/media",
            {
                "media_type": "REELS",
                "video_url": video_url,
                "caption": item["description"],
                "share_to_feed": "true",
            },
        )
        container_id = str(created["id"])
        for _ in range(30):
            status = self.request(container_id, {"fields": "status_code"}, post=False)
            if status.get("status_code") == "FINISHED":
                break
            if status.get("status_code") in {"ERROR", "EXPIRED"}:
                raise RuntimeError(f"Instagram container status: {status.get('status_code')}")
            time.sleep(10)
        else:
            raise RuntimeError("Instagram media processing timed out")
        published = self.request(
            f"{self.user_id}/media_publish",
            {"creation_id": container_id},
        )
        media_id = str(published["id"])
        media = self.request(media_id, {"fields": "permalink"}, post=False)
        return media_id, str(media.get("permalink") or "")


def publisher_for(platform: str, *, dry_run: bool):
    if dry_run:
        return DryRunPublisher()
    if platform == "youtube":
        return YouTubePublisher()
    if platform == "instagram":
        return InstagramPublisher()
    raise RuntimeError(f"Unsupported platform: {platform}")
