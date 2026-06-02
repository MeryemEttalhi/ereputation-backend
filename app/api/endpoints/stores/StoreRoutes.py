from fastapi import APIRouter, Depends
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.database import get_database
from app.core.Dependencies import get_current_user
from app.controllers.StoreController import StoreController
from app.controllers.ReviewController import ReviewController
from app.dto.StoreDto import StoreResponse
from app.dto.ReviewDto import ReviewResponse
from app.models.User import UserModel

router = APIRouter(prefix="/stores", tags=["Stores"])


@router.get(
    "/{store_id}",
    response_model=StoreResponse,
    summary="Get a store by ID",
    responses={
        404: {"description": "Store not found"},
    },
)
async def get_store_by_id(
    store_id: str,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: UserModel = Depends(get_current_user),
) -> StoreResponse:
    """
    Retrieve a single store by its MongoDB ObjectId.
    """
    return await StoreController(db).retrieve_store(store_id)


@router.get(
    "/{store_id}/reviews",
    response_model=list[ReviewResponse],
    summary="List all reviews for a store",
    responses={
        404: {"description": "Store not found"},
    },
)
async def list_store_reviews(
    store_id: str,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: UserModel = Depends(get_current_user),
) -> list[ReviewResponse]:
    """
    Return all reviews associated with the given store.
    """
    return await ReviewController(db).list_reviews(store_id)
