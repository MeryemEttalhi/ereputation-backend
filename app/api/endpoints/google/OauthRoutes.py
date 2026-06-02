from fastapi import APIRouter, Depends
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.database import get_database
from app.core.Dependencies import get_current_user
from app.controllers.google.OauthController import OauthController
from app.dto.google.OauthDto import OauthConsentUrlResponse
from app.models.User import UserModel

router = APIRouter(prefix="/google/oauth", tags=["Google OAuth"])


@router.get(
    "/consent-url",
    response_model=OauthConsentUrlResponse,
    summary="Get Google OAuth2 consent URL",
    responses={
        500: {"description": "Failed to generate consent URL"},
    },
)
async def consent_url(
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: UserModel = Depends(get_current_user),
) -> OauthConsentUrlResponse:
    """
    Returns the Google OAuth2 consent URL.
    The frontend opens this URL so the user can grant access to Google Business Profile.
    """
    return await OauthController(db).consent_url(current_user)
