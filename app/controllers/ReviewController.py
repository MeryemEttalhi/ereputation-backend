from fastapi import HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.services.mock.MockReviewService import seed_mock_reviews, get_reviews, get_review
from app.dto.ReviewDto import ReviewResponse


class ReviewController:

    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db

    async def seed_reviews(self, store_id: str) -> list[ReviewResponse]:
        reviews = await seed_mock_reviews(store_id, self.db)
        return [ReviewResponse.from_model(r) for r in reviews]

    async def list_reviews(self, store_id: str) -> list[ReviewResponse]:
        reviews = await get_reviews(store_id, self.db)
        return [ReviewResponse.from_model(r) for r in reviews]

    async def retrieve_review(self, review_id: str) -> ReviewResponse:
        review = await get_review(review_id, self.db)
        if review is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Review not found"
            )
        return ReviewResponse.from_model(review)
