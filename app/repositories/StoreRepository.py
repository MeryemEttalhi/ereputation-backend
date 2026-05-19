from typing import Optional
from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.models.Store import StoreModel
from app.db.Collections import Collections


class StoreRepository:
    """
    Handles all MongoDB operations for the stores collection.
    No business logic here - only database operations.
    """

    def __init__(self, db: AsyncIOMotorDatabase):
        self.collection = db[Collections.STORES]

    # ──────────────────────────────────────────────
    # CREATE
    # ──────────────────────────────────────────────

    async def create(self, store: StoreModel) -> StoreModel:
        """Insert a new store in MongoDB"""
        await self.collection.insert_one(store.to_dict())
        return store

    # ──────────────────────────────────────────────
    # READ
    # ──────────────────────────────────────────────

    async def find_by_id(self, store_id: str) -> Optional[StoreModel]:
        """Find a store by its MongoDB ID"""
        doc = await self.collection.find_one({"_id": ObjectId(store_id)})
        if doc is None:
            return None
        return StoreModel.from_dict(doc)

    async def find_by_company(self, company_id: str) -> list[StoreModel]:
        """Find all stores belonging to a company"""
        cursor = self.collection.find({"company_id": ObjectId(company_id)})
        docs = await cursor.to_list(length=None)
        return [StoreModel.from_dict(doc) for doc in docs]

    async def find_by_google_location_id(self, google_location_id: str) -> Optional[StoreModel]:
        """Find a store by its Google Business location ID"""
        doc = await self.collection.find_one({"google_location_id": google_location_id})
        if doc is None:
            return None
        return StoreModel.from_dict(doc)

    async def exists_in_company(self, name: str, company_id: str) -> bool:
        """Check if a store with the same name already exists in the company"""
        count = await self.collection.count_documents(
            {"name": name, "company_id": ObjectId(company_id)}, limit=1
        )
        return count > 0

    # ──────────────────────────────────────────────
    # UPDATE
    # ──────────────────────────────────────────────

    async def update(self, store_id: str, fields: dict) -> None:
        """Update specific fields of a store"""
        await self.collection.update_one(
            {"_id": ObjectId(store_id)},
            {"$set": fields}
        )

    async def update_rating_stats(self, store_id: str, average_rating: float, total_reviews: int) -> None:
        """Update average rating and total reviews count after a sync"""
        await self.collection.update_one(
            {"_id": ObjectId(store_id)},
            {"$set": {
                "average_rating": average_rating,
                "total_reviews": total_reviews,
            }}
        )

    # ──────────────────────────────────────────────
    # DELETE
    # ──────────────────────────────────────────────

    async def delete(self, store_id: str) -> None:
        """Delete a store by its MongoDB ID"""
        await self.collection.delete_one({"_id": ObjectId(store_id)})
