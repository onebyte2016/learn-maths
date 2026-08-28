"""Cloudflare Stream integration: upload URLs for admins, signed playback URLs for students."""

import time

import jwt
import requests
from django.conf import settings

CF_API_BASE = "https://api.cloudflare.com/client/v4"


def _headers():
    return {"Authorization": f"Bearer {settings.CLOUDFLARE_STREAM_API_TOKEN}"}


def create_direct_upload_url(max_duration_seconds: int = 3600) -> dict:
    """
    Requests a one-time direct-upload URL from Cloudflare Stream so the admin
    dashboard can upload large lesson videos straight from the browser
    without the file passing through our own server.

    Returns {"uploadURL": ..., "uid": ...}. Store `uid` on the Lesson once
    the upload completes (Cloudflare webhooks or a manual "sync" action can
    confirm processing is done).
    """
    url = f"{CF_API_BASE}/accounts/{settings.CLOUDFLARE_ACCOUNT_ID}/stream/direct_upload"
    resp = requests.post(
        url,
        headers=_headers(),
        json={"maxDurationSeconds": max_duration_seconds, "requireSignedURLs": True},
        timeout=15,
    )
    resp.raise_for_status()
    result = resp.json()["result"]
    return {"upload_url": result["uploadURL"], "uid": result["uid"]}


def get_video_status(video_uid: str) -> dict:
    url = f"{CF_API_BASE}/accounts/{settings.CLOUDFLARE_ACCOUNT_ID}/stream/{video_uid}"
    resp = requests.get(url, headers=_headers(), timeout=15)
    resp.raise_for_status()
    return resp.json()["result"]


def get_signed_playback_token(video_uid: str, expires_in_seconds: int = 3600) -> str:
    """
    Signs a short-lived JWT so the HLS/DASH manifest URL
    (https://customer-<code>.cloudflarestream.com/<TOKEN>/manifest/video.m3u8)
    only works for a limited time and can't just be shared/downloaded freely.

    Requires a Stream signing key (CLOUDFLARE_STREAM_SIGNING_KEY_ID +
    CLOUDFLARE_STREAM_SIGNING_KEY_PEM) created via the Cloudflare Stream API.
    In local dev without real Cloudflare credentials, this raises so callers
    can fall back to a placeholder video for testing.
    """
    if not (settings.CLOUDFLARE_STREAM_SIGNING_KEY_ID and settings.CLOUDFLARE_STREAM_SIGNING_KEY_PEM):
        raise RuntimeError(
            "Cloudflare Stream signing key is not configured. "
            "Set CLOUDFLARE_STREAM_SIGNING_KEY_ID / CLOUDFLARE_STREAM_SIGNING_KEY_PEM."
        )

    now = int(time.time())
    payload = {
        "sub": video_uid,
        "kid": settings.CLOUDFLARE_STREAM_SIGNING_KEY_ID,
        "exp": now + expires_in_seconds,
        "nbf": now - 30,
    }
    token = jwt.encode(
        payload,
        settings.CLOUDFLARE_STREAM_SIGNING_KEY_PEM,
        algorithm="RS256",
        headers={"kid": settings.CLOUDFLARE_STREAM_SIGNING_KEY_ID},
    )
    return token


def get_playback_url(video_uid: str) -> str:
    """
    Returns an iframe-embeddable Cloudflare Stream URL (handles HLS/DASH,
    adaptive bitrate, and thumbnails automatically -- the frontend just
    drops this straight into an <iframe>). Falls back to the unsigned
    per-video URL in local dev when no signing key is configured yet.
    """
    try:
        token = get_signed_playback_token(video_uid)
        return f"https://customer-cloudflarestream.com/{token}/iframe"
    except RuntimeError:
        return f"https://customer-cloudflarestream.com/{video_uid}/iframe"
