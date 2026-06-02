from fastapi import APIRouter, Depends
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.database import get_database
from app.core.Dependencies import get_current_user
from app.controllers.google.BusinessProfileController import BusinessProfileController
from app.dto.google.BusinessProfileDto import BusinessProfileSyncResponse
from app.models.User import UserModel

router = APIRouter(prefix="/google/business-profile", tags=["Google Business Profile"])


@router.post(
    "/sync/{token_id}",
    response_model=BusinessProfileSyncResponse,
    summary="Sync stores and reviews from a specific Google Business Profile account",
    responses={
        400: {"description": "Token expired or account not properly configured"},
        401: {"description": "Not authenticated"},
        404: {"description": "Token not found or not owned by user's company"},
        502: {"description": "Google Business Profile API call failed"},
    },
)
async def sync(
    token_id: str,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: UserModel = Depends(get_current_user),
) -> BusinessProfileSyncResponse:
    """
    Syncs stores and reviews from ONE specific Google Business Profile account,
    identified by token_id. The user must own this token (multi-tenant security
    check enforced inside the controller).

    Call GET /api/google/connections first to retrieve the list of available
    token_ids for the authenticated user's company.
    """
    return await BusinessProfileController(db).sync(
        current_user=current_user,
        token_id=token_id,
    )
