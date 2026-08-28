"""Jitsi Meet integration: room join links, with optional JWT auth for a self-hosted instance."""

import time

import jwt
from django.conf import settings

from .models import LiveClass


def build_join_info(live_class: LiveClass, user) -> dict:
    """
    Returns everything the frontend's Jitsi embed (react-sdk or the iframe
    API) needs to join the room.

    With no JWT app configured (default: public meet.jit.si), the room name
    itself is the only "secret" -- fine for early development. Once
    JITSI_JWT_APP_ID/SECRET point at a self-hosted Jitsi instance, every
    join is signed so only authenticated, subscribed students/teachers can
    get in, and moderator rights are granted to admin/teacher accounts.
    """
    info = {
        "domain": settings.JITSI_DOMAIN,
        "room_name": live_class.room_name,
        "jwt": None,
        "display_name": user.get_full_name() or user.email,
    }

    if settings.JITSI_JWT_APP_ID and settings.JITSI_JWT_APP_SECRET:
        now = int(time.time())
        is_moderator = getattr(user, "role", None) == "admin"
        payload = {
            "iss": settings.JITSI_JWT_APP_ID,
            "aud": "jitsi",
            "sub": settings.JITSI_DOMAIN,
            "room": live_class.room_name,
            "exp": now + 60 * 60 * 3,
            "nbf": now - 10,
            "context": {
                "user": {
                    "name": info["display_name"],
                    "email": user.email,
                    "moderator": is_moderator,
                }
            },
        }
        info["jwt"] = jwt.encode(payload, settings.JITSI_JWT_APP_SECRET, algorithm="HS256")

    return info
