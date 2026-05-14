from datetime import datetime
from typing import Optional
from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.models.User import UserModel, UserStatus
from app.db.Collections import Collections


class UserRepository:
    """
    Handles all MongoDB operations for the users collection.
    No business logic here - only database operations.
    """

    def __init__(self, db: AsyncIOMotorDatabase):
        self.collection = db[Collections.USERS]

    # ──────────────────────────────────────────────
    # CREATE
    # ──────────────────────────────────────────────

    async def create(self, user: UserModel) -> UserModel:
        """Insert a new user in MongoDB"""
        await self.collection.insert_one(user.to_dict())
        return user

    # ──────────────────────────────────────────────
    # READ
    # ──────────────────────────────────────────────

    async def find_by_id(self, user_id: str) -> Optional[UserModel]:
        """Find a user by his MongoDB ID"""
        doc = await self.collection.find_one({"_id": ObjectId(user_id)})
        if doc is None:
            return None
        return UserModel.from_dict(doc)

    async def find_by_email(self, email: str) -> Optional[UserModel]:
        """Find a user by his email"""
        doc = await self.collection.find_one({"user_email": email.lower()})
        if doc is None:
            return None
        return UserModel.from_dict(doc)

    async def email_exists(self, email: str) -> bool:
        """Check if an email is already used"""
        count = await self.collection.count_documents(
            {"user_email": email.lower()}, limit=1
        )
        return count > 0

    # ──────────────────────────────────────────────
    # UPDATE
    # ──────────────────────────────────────────────

    async def update_email(self, user_id: str, email: str) -> None:
        """Update user email after step 2"""
        await self.collection.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": {
                "user_email": email.lower(),
                "updated_at": datetime.utcnow()
            }}
        )

    async def update_status(self, user_id: str, status: UserStatus) -> None:
        """Update user status (pending / verified / active / inactive)"""
        await self.collection.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": {
                "status": status,
                "updated_at": datetime.utcnow()
            }}
        )

    async def activate_account(self, user_id: str) -> None:
        """Mark email as verified and activate account in one query"""
        await self.collection.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": {
                "email_verified": True,
                "status": UserStatus.ACTIVE,
                "updated_at": datetime.utcnow()
            }}
        )

    async def update_email_verified(self, user_id: str) -> None:
        """Mark email as verified after step 3"""
        await self.collection.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": {
                "email_verified": True,
                "status": UserStatus.VERIFIED,
                "updated_at": datetime.utcnow()
            }}
        )

    async def update_password(self, user_id: str, hashed_password: str) -> None:
        """Save hashed password and activate account after step 4"""
        await self.collection.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": {
                "hashed_password": hashed_password,
                "status": UserStatus.ACTIVE,
                "updated_at": datetime.utcnow()
            }}
        )

    async def update_last_login(self, user_id: str) -> None:
        """Update last login date after successful login"""
        await self.collection.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": {
                "last_login": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }}
        )