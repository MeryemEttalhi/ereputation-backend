from datetime import datetime, timezone
from typing import Optional
from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.encryption import encrypt_value, decrypt_value
from app.models.GoogleToken import GoogleTokenModel
from app.models.enums.google import GoogleConnectionType, GoogleTokenStatus
from app.db.Collections import Collections


class GoogleTokenRepository:
    """
    Handles all MongoDB operations for the google_tokens collection.
    Multiple documents can exist per company — one per (connection_type, google_account_name) pair.

    Encryption: access_token and refresh_token are encrypted at rest using Fernet symmetric
    encryption. Encryption happens just before MongoDB writes; decryption happens immediately
    after MongoDB reads. Models and services always receive plaintext values.
    """

    def __init__(self, db: AsyncIOMotorDatabase):
        self.collection = db[Collections.GOOGLE_TOKENS]

    @staticmethod
    def _encrypt_doc(doc: dict) -> dict:
        """Encrypt sensitive token fields before writing to MongoDB."""
        result = dict(doc)
        result["access_token"] = encrypt_value(result["access_token"])
        if result.get("refresh_token"):
            result["refresh_token"] = encrypt_value(result["refresh_token"])
        return result

    @staticmethod
    def _decrypt_doc(doc: dict) -> dict:
        """Decrypt sensitive token fields after reading from MongoDB."""
        result = dict(doc)
        result["access_token"] = decrypt_value(result["access_token"])
        if result.get("refresh_token"):
            result["refresh_token"] = decrypt_value(result["refresh_token"])
        return result

    # ──────────────────────────────────────────────
    # CREATE
    # ──────────────────────────────────────────────

    async def create(self, token: GoogleTokenModel) -> None:
        """Insert a new Google token document. access_token and refresh_token are encrypted."""
        await self.collection.insert_one(self._encrypt_doc(token.to_dict()))

    # ──────────────────────────────────────────────
    # READ
    # ──────────────────────────────────────────────

    async def find_by_id(self, token_id: str) -> Optional[GoogleTokenModel]:
        """Find a token by its document ID. Returns decrypted model."""
        doc = await self.collection.find_one({"_id": ObjectId(token_id)})
        return GoogleTokenModel.from_dict(self._decrypt_doc(doc)) if doc else None

    async def find_all_by_company(self, company_id: str) -> list[GoogleTokenModel]:
        """Return all token documents for a company, regardless of status. Returns decrypted models."""
        cursor = self.collection.find({"company_id": ObjectId(company_id)})
        return [GoogleTokenModel.from_dict(self._decrypt_doc(doc)) async for doc in cursor]

    async def find_active_by_company_and_type(
        self,
        company_id: str,
        connection_type: GoogleConnectionType,
    ) -> list[GoogleTokenModel]:
        """Return all ACTIVE tokens for a given company and connection type. Returns decrypted models."""
        cursor = self.collection.find({
            "company_id": ObjectId(company_id),
            "connection_type": connection_type.value,
            "status": GoogleTokenStatus.ACTIVE.value,
        })
        return [GoogleTokenModel.from_dict(self._decrypt_doc(doc)) async for doc in cursor]

    async def find_by_company_account_and_type(
        self,
        company_id: str,
        google_account_name: str,
        connection_type: GoogleConnectionType,
    ) -> Optional[GoogleTokenModel]:
        """
        Find a token by (company, Google account resource name, connection type),
        regardless of status. Used before create to detect existing connections —
        enables reactivation of DISCONNECTED/REVOKED tokens instead of duplicates.
        Returns decrypted model.
        """
        doc = await self.collection.find_one({
            "company_id": ObjectId(company_id),
            "google_account_name": google_account_name,
            "connection_type": connection_type.value,
        })
        return GoogleTokenModel.from_dict(self._decrypt_doc(doc)) if doc else None

    # ──────────────────────────────────────────────
    # UPDATE
    # ──────────────────────────────────────────────

    async def update_tokens(
        self,
        token_id: str,
        access_token: str,
        expires_at: datetime,
    ) -> None:
        """
        Persist a refreshed access token. Resets status to ACTIVE and clears
        last_error — a successful refresh means the token is healthy again.
        access_token is encrypted before writing.
        """
        await self.collection.update_one(
            {"_id": ObjectId(token_id)},
            {"$set": {
                "access_token": encrypt_value(access_token),
                "expires_at": expires_at,
                "status": GoogleTokenStatus.ACTIVE.value,
                "last_error": None,
                "updated_at": datetime.now(timezone.utc),
            }},
        )

    async def update_status(
        self,
        token_id: str,
        status: GoogleTokenStatus,
        last_error: str | None = None,
    ) -> None:
        """Transition a token to a new status (REVOKED, ERROR, DISCONNECTED, …)."""
        await self.collection.update_one(
            {"_id": ObjectId(token_id)},
            {"$set": {
                "status": status.value,
                "last_error": last_error,
                "updated_at": datetime.now(timezone.utc),
            }},
        )

    async def update_last_used_at(self, token_id: str) -> None:
        """Record the timestamp of the last successful API call with this token."""
        await self.collection.update_one(
            {"_id": ObjectId(token_id)},
            {"$set": {"last_used_at": datetime.now(timezone.utc)}},
        )

    async def update_full(
        self,
        token_id: str,
        access_token: str,
        refresh_token: str | None,
        expires_at: datetime,
        google_account_email: str | None,
        scopes: list[str],
    ) -> None:
        """
        Full token update used by the OAuth callback when updating or reactivating
        an existing connection. Resets status to ACTIVE and clears last_error.
        Distinct from update_tokens, which is used only for transparent refresh.
        access_token and refresh_token are encrypted before writing.
        """
        await self.collection.update_one(
            {"_id": ObjectId(token_id)},
            {"$set": {
                "access_token": encrypt_value(access_token),
                "refresh_token": encrypt_value(refresh_token) if refresh_token else None,
                "expires_at": expires_at,
                "google_account_email": google_account_email,
                "scopes": scopes,
                "status": GoogleTokenStatus.ACTIVE.value,
                "last_error": None,
                "updated_at": datetime.now(timezone.utc),
            }},
        )
