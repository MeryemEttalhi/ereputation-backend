from typing import Optional
from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.models.Company import CompanyModel
from app.db.Collections import Collections


class CompanyRepository:
    """
    Handles all MongoDB operations for the companies collection.
    No business logic here - only database operations.
    """

    def __init__(self, db: AsyncIOMotorDatabase):
        self.collection = db[Collections.COMPANIES]

    # ──────────────────────────────────────────────
    # CREATE
    # ──────────────────────────────────────────────

    async def create(self, company: CompanyModel) -> CompanyModel:
        """Insert a new company in MongoDB"""
        await self.collection.insert_one(company.to_dict())
        return company

    # ──────────────────────────────────────────────
    # READ
    # ──────────────────────────────────────────────

    async def find_by_id(self, company_id: str) -> Optional[CompanyModel]:
        """Find a company by his MongoDB ID"""
        doc = await self.collection.find_one({"_id": ObjectId(company_id)})
        if doc is None:
            return None
        return CompanyModel.from_dict(doc)

    async def find_by_email(self, email: str) -> Optional[CompanyModel]:
        """Find a company by his email"""
        doc = await self.collection.find_one({"email": email.lower()})
        if doc is None:
            return None
        return CompanyModel.from_dict(doc)

    async def email_exists(self, email: str) -> bool:
        """Check if a company email is already used"""
        count = await self.collection.count_documents(
            {"email": email.lower()}, limit=1
        )
        return count > 0