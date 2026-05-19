from fastapi import APIRouter, Depends
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.database import get_database
from app.core.Dependencies import get_current_user
from app.controllers.ReviewController import ReviewController
from app.dto.ReviewDto import ReviewResponse
from app.models.User import UserModel

router = APIRouter(prefix="/reviews", tags=["Reviews"])


@router.post(
    "/seed/{store_id}",
    response_model=list[ReviewResponse],
    status_code=201,
    summary="Seed mock reviews for a store"
)
async def seed_reviews(
    store_id: str,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: UserModel = Depends(get_current_user),
) -> list[ReviewResponse]:
    controller = ReviewController(db)
    return await controller.seed_reviews(store_id)


@router.get(
    "/{store_id}",
    response_model=list[ReviewResponse],
    summary="List all reviews for a store"
)
async def list_reviews(
    store_id: str,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: UserModel = Depends(get_current_user),
) -> list[ReviewResponse]:
    controller = ReviewController(db)
    return await controller.list_reviews(store_id)


@router.get(
    "/{review_id}/detail",
    response_model=ReviewResponse,
    summary="Get a review by ID"
)
async def retrieve_review(
    review_id: str,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: UserModel = Depends(get_current_user),
) -> ReviewResponse:
    controller = ReviewController(db)
    return await controller.retrieve_review(review_id)
