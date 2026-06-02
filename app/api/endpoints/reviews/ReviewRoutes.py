from fastapi import APIRouter, Depends
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.database import get_database
from app.core.Dependencies import get_current_user
from app.controllers.ReviewController import ReviewController
from app.dto.ReviewDto import ReviewResponse
from app.models.User import UserModel

router = APIRouter(prefix="/reviews", tags=["Reviews"])


@router.get(
    "/{review_id}",
    response_model=ReviewResponse,
    summary="Get a review by ID",
    responses={
        404: {"description": "Review not found"},
    },
)
async def get_review_by_id(
    review_id: str,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: UserModel = Depends(get_current_user),
) -> ReviewResponse:
    """
    Retrieve a single review by its MongoDB ObjectId.
    """
    return await ReviewController(db).retrieve_review(review_id)
