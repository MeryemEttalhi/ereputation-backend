# ─────────────────────────────────────────────────────────────────────────────
# LEGACY ROUTE — DO NOT RENAME OR REMOVE without updating Google Cloud Console.
#
# This callback URL (/api/v1/google/callback) is registered as an
# "Authorized redirect URI" in the Google Cloud Console OAuth2 credentials.
# Changing it here without updating the Console first will cause a
# redirect_uri_mismatch error from Google and break the entire OAuth flow.
#
# When the Console configuration can be updated, this file should be deleted
# and the callback moved to OauthRoutes.py under /api/google/oauth/callback.
# ─────────────────────────────────────────────────────────────────────────────

from fastapi import APIRouter, Depends, Query
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.database import get_database
from app.controllers.google.OauthController import OauthController
from app.dto.google.OauthDto import OauthCallbackResponse

router = APIRouter(prefix="/v1/google", tags=["Google OAuth"], include_in_schema=False)


@router.get(
    "/callback",
    response_model=OauthCallbackResponse,
)
async def callback(
    code: str = Query(..., description="Authorization code from Google"),
    state: str = Query(..., description="Anti-CSRF state parameter"),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> OauthCallbackResponse:
    """Legacy callback URL — see file header for context."""
    return await OauthController(db).handle_callback(code, state)
