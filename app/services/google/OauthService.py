import secrets
from dataclasses import dataclass
from urllib.parse import urlencode

import httpx
import redis.asyncio as redis

from app.core.Config import settings
from app.core.exceptions import GoogleAuthError, GoogleAPIError, GoogleInvalidStateError

_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
_TOKEN_URL = "https://oauth2.googleapis.com/token"
_USERINFO_URL = "https://www.googleapis.com/oauth2/v3/userinfo"

SCOPES = [
    "https://www.googleapis.com/auth/business.manage",
    "openid",
    "email",
    "profile",
]
_SCOPE = " ".join(SCOPES)

_STATE_TTL = 600  # seconds


redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)


@dataclass(frozen=True)
class GoogleUserInfo:
    sub: str            # Google account unique ID (stable, never changes)
    email: str
    email_verified: bool
    name: str | None
    picture: str | None
    locale: str | None


async def build_consent_url(user_id: str) -> tuple[str, str]:
    """
    Build the Google OAuth2 consent URL and persist the anti-CSRF state in Redis (TTL 10 min).
    access_type=offline + prompt=consent ensures Google always returns a refresh_token.
    Returns (consent_url, state).
    GET https://accounts.google.com/o/oauth2/v2/auth
    """
    state = secrets.token_urlsafe(32)
    await redis_client.set(f"oauth_state:{state}", user_id, ex=_STATE_TTL)

    params = {
        "client_id": settings.GOOGLE_CLIENT_ID,
        "redirect_uri": settings.GOOGLE_REDIRECT_URI,
        "response_type": "code",
        "scope": _SCOPE,
        "access_type": "offline",
        "prompt": "consent",
        "state": state,
    }

    return f"{_AUTH_URL}?{urlencode(params)}", state


async def exchange_authorization_code(code: str, state: str) -> dict:
    """
    Validate the anti-CSRF state against Redis, then exchange the authorization code
    for access + refresh tokens. State is deleted on first use to prevent replay attacks.
    Returns: { user_id, access_token, refresh_token, expires_in, token_type }
    POST https://oauth2.googleapis.com/token  (grant_type=authorization_code)
    """
    redis_key = f"oauth_state:{state}"
    user_id = await redis_client.get(redis_key)
    if user_id is None:
        raise GoogleInvalidStateError("Invalid or expired OAuth state — possible CSRF attempt")

    await redis_client.delete(redis_key)

    async with httpx.AsyncClient() as client:
        response = await client.post(
            _TOKEN_URL,
            data={
                "client_id": settings.GOOGLE_CLIENT_ID,
                "client_secret": settings.GOOGLE_CLIENT_SECRET,
                "code": code,
                "grant_type": "authorization_code",
                "redirect_uri": settings.GOOGLE_REDIRECT_URI,
            },
        )

    if response.status_code != 200:
        raise GoogleAuthError(f"Token exchange failed: {response.text}")

    data = response.json()
    return {
        "user_id": user_id,
        "access_token": data["access_token"],
        "refresh_token": data.get("refresh_token"),
        "expires_in": data.get("expires_in", 3600),
        "token_type": data.get("token_type", "Bearer"),
    }


async def refresh_access_token(refresh_token: str) -> dict:
    """
    Exchange a refresh_token for a new access_token.
    Google does not return a new refresh_token in this response.
    Returns: { access_token, expires_in }
    POST https://oauth2.googleapis.com/token  (grant_type=refresh_token)
    """
    async with httpx.AsyncClient() as client:
        response = await client.post(
            _TOKEN_URL,
            data={
                "client_id": settings.GOOGLE_CLIENT_ID,
                "client_secret": settings.GOOGLE_CLIENT_SECRET,
                "refresh_token": refresh_token,
                "grant_type": "refresh_token",
            },
        )

    if response.status_code != 200:
        raise GoogleAuthError(f"Token refresh failed: {response.text}")

    data = response.json()
    return {
        "access_token": data["access_token"],
        "expires_in": data.get("expires_in", 3600),
    }


async def fetch_google_userinfo(access_token: str) -> GoogleUserInfo:
    """
    Fetch the authenticated user's profile via the OpenID Connect userinfo endpoint.

    Endpoint : GET https://www.googleapis.com/oauth2/v3/userinfo
    Auth      : Bearer <access_token>
    Scope     : openid email profile  (must be included in the consent scope)

    Returned fields
    ───────────────
    Guaranteed : sub (stable Google account ID), email, email_verified
    Optional   : name, picture, locale  (absent if not granted or not set)

    Raises
    ──────
    GoogleAPIError — HTTP call failed, or sub/email missing from the response
                     (defensive check: Google should always return these when
                     the openid + email scopes were granted).
    """
    async with httpx.AsyncClient() as client:
        response = await client.get(
            _USERINFO_URL,
            headers={"Authorization": f"Bearer {access_token}"},
        )

    if response.status_code != 200:
        raise GoogleAPIError(f"Failed to fetch userinfo: {response.text}")

    data = response.json()

    sub = data.get("sub")
    email = data.get("email")

    if not sub or not email:
        raise GoogleAPIError(
            "Google userinfo response is missing required fields (sub, email). "
            "Ensure the openid and email scopes are included in the consent request."
        )

    return GoogleUserInfo(
        sub=sub,
        email=email,
        email_verified=data.get("email_verified", False),
        name=data.get("name"),
        picture=data.get("picture"),
        locale=data.get("locale"),
    )
