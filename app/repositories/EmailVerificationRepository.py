from typing import Optional
from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.models.EmailVerification import EmailVerificationModel
from app.db.Collections import Collections


class EmailVerificationRepository:
    """
    Handles all MongoDB operations for the email_verifications collection.
    No business logic here - only database operations.
    """

    def __init__(self, db: AsyncIOMotorDatabase):
        self.collection = db[Collections.EMAIL_VERIFICATIONS]

    # ──────────────────────────────────────────────
    # CREATE
    # ──────────────────────────────────────────────

    async def create(self, verification: EmailVerificationModel) -> EmailVerificationModel:
        """Insert a new OTP verification in MongoDB"""
        await self.collection.insert_one(verification.to_dict())
        return verification

    # ──────────────────────────────────────────────
    # READ
    # ──────────────────────────────────────────────

    async def find_by_user_id(self, user_id: str) -> Optional[EmailVerificationModel]:
        """
        Find the latest OTP for a user.
        Returns the most recent one that is not used yet.
        """
        doc = await self.collection.find_one(
            {
                "user_id": ObjectId(user_id),
                "used": False
            },
            sort=[("created_at", -1)]  # get the most recent one
        )
        if doc is None:
            return None
        return EmailVerificationModel.from_dict(doc)

    # ──────────────────────────────────────────────
    # UPDATE
    # ──────────────────────────────────────────────

    async def mark_as_used(self, verification_id: str) -> None:
        """Mark OTP as used after successful verification at step 3"""
        await self.collection.update_one(
            {"_id": ObjectId(verification_id)},
            {"$set": {"used": True}}
        )

    # ──────────────────────────────────────────────
    # DELETE
    # ──────────────────────────────────────────────

    async def delete_by_user_id(self, user_id: str) -> None:
        """Delete all OTP codes for a user"""
        await self.collection.delete_many(
            {"user_id": ObjectId(user_id)}
        )