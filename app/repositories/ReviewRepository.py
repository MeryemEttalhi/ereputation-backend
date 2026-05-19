from typing import Optional
from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.models.Review import ReviewModel
from app.db.Collections import Collections


class ReviewRepository:
    """
    Handles all MongoDB operations for the reviews collection.
    No business logic here - only database operations.
    """

    def __init__(self, db: AsyncIOMotorDatabase):
        self.collection = db[Collections.REVIEWS]

    # ──────────────────────────────────────────────
    # CREATE
    # ──────────────────────────────────────────────

    async def create(self, review: ReviewModel) -> ReviewModel:
        """Insert a new review in MongoDB"""
        await self.collection.insert_one(review.to_dict())
        return review

    async def create_many(self, reviews: list[ReviewModel]) -> int:
        """Bulk insert reviews — used during mock seed or Google sync"""
        if not reviews:
            return 0
        docs = [r.to_dict() for r in reviews]
        result = await self.collection.insert_many(docs)
        return len(result.inserted_ids)

    # ──────────────────────────────────────────────
    # READ
    # ──────────────────────────────────────────────

    async def find_by_id(self, review_id: str) -> Optional[ReviewModel]:
        """Find a review by its MongoDB ID"""
        doc = await self.collection.find_one({"_id": ObjectId(review_id)})
        if doc is None:
            return None
        return ReviewModel.from_dict(doc)

    async def find_by_store(self, store_id: str) -> list[ReviewModel]:
        """Find all reviews for a given store, sorted by review_date desc"""
        cursor = self.collection.find(
            {"store_id": ObjectId(store_id)},
            sort=[("review_date", -1)]
        )
        docs = await cursor.to_list(length=None)
        return [ReviewModel.from_dict(doc) for doc in docs]

    async def find_unanalyzed_by_store(self, store_id: str) -> list[ReviewModel]:
        """Find reviews not yet processed by AI analysis"""
        cursor = self.collection.find(
            {"store_id": ObjectId(store_id), "is_analyzed": False}
        )
        docs = await cursor.to_list(length=None)
        return [ReviewModel.from_dict(doc) for doc in docs]

    async def google_review_id_exists(self, google_review_id: str) -> bool:
        """Check if a Google review was already imported"""
        count = await self.collection.count_documents(
            {"google_review_id": google_review_id}, limit=1
        )
        return count > 0

    # ──────────────────────────────────────────────
    # UPDATE
    # ──────────────────────────────────────────────

    async def mark_as_analyzed(self, review_id: str, sentiment_label: str) -> None:
        """Mark a review as analyzed and save the sentiment label"""
        await self.collection.update_one(
            {"_id": ObjectId(review_id)},
            {"$set": {
                "sentiment_label": sentiment_label,
                "is_analyzed": True,
            }}
        )

    async def save_company_reply(self, review_id: str, reply_text: str) -> None:
        """Save the company reply to a review"""
        from datetime import datetime
        await self.collection.update_one(
            {"_id": ObjectId(review_id)},
            {"$set": {
                "company_reply_text": reply_text,
                "reply_date": datetime.utcnow(),
            }}
        )

    # ──────────────────────────────────────────────
    # DELETE
    # ──────────────────────────────────────────────

    async def delete_by_store(self, store_id: str) -> None:
        """Delete all reviews for a store (used when deleting a store)"""
        await self.collection.delete_many({"store_id": ObjectId(store_id)})
