from fastapi import APIRouter, Depends
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.database import get_database
from app.core.Dependencies import get_current_user
from app.controllers.google.ConnectionsController import ConnectionsController
from app.dto.google.ConnectionsDto import ConnectionsListResponse, DisconnectResponse
from app.models.User import UserModel

router = APIRouter(prefix="/google/connections", tags=["Google Connections"])


@router.get(
    "",
    response_model=ConnectionsListResponse,
    summary="List all Google connections of the user's company",
    responses={
        401: {"description": "Not authenticated"},
    },
)
async def list_connections(
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: UserModel = Depends(get_current_user),
) -> ConnectionsListResponse:
    """
    Returns all Google connections (active, disconnected, revoked, error)
    for the authenticated user's company. Used by the UI to display
    and manage connected accounts.
    """
    return await ConnectionsController(db).list_connections(current_user)


@router.delete(
    "/{token_id}",
    response_model=DisconnectResponse,
    summary="Disconnect a Google connection (soft delete)",
    responses={
        400: {"description": "Connection already disconnected"},
        401: {"description": "Not authenticated"},
        404: {"description": "Connection not found"},
    },
)
async def disconnect(
    token_id: str,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: UserModel = Depends(get_current_user),
) -> DisconnectResponse:
    """
    Soft-disconnects a Google connection. Token stays in database
    to allow reactivation if the user re-authenticates the same
    Google account later.
    """
    return await ConnectionsController(db).disconnect(
        current_user=current_user,
        token_id=token_id,
    )
