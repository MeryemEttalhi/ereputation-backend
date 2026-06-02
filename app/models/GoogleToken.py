from datetime import datetime, timedelta, timezone
from typing import Optional
from bson import ObjectId

from app.models.enums.google import GoogleConnectionType, GoogleTokenStatus


class GoogleTokenModel:
    """
    MongoDB Collection: google_tokens

    One document per (company_id, connection_type, google_account_name) triplet.
    A single company can have multiple documents — one per connected Google account
    and per service type (BUSINESS_PROFILE, SEARCH_CONSOLE, …).
    """

    def __init__(
        self,
        company_id: ObjectId,
        user_id: ObjectId,
        connection_type: GoogleConnectionType,
        access_token: str,
        expires_at: datetime,
        status: GoogleTokenStatus = GoogleTokenStatus.ACTIVE,
        refresh_token: Optional[str] = None,
        token_type: str = "Bearer",
        google_account_name: Optional[str] = None,
        google_account_email: Optional[str] = None,
        scopes: Optional[list[str]] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None,
        last_used_at: Optional[datetime] = None,
        last_error: Optional[str] = None,
        _id: Optional[ObjectId] = None,
    ):
        self._id = _id or ObjectId()
        self.company_id = company_id
        self.user_id = user_id
        self.connection_type = connection_type
        self.status = status
        self.access_token = access_token
        self.refresh_token = refresh_token
        self.token_type = token_type
        self.expires_at = expires_at
        # Google API resource name, e.g. "accounts/111222333".
        # NOT a human-readable name — use google_account_email for UI display.
        self.google_account_name = google_account_name
        self.google_account_email = google_account_email
        self.scopes = scopes or []
        self.created_at = created_at or datetime.now(timezone.utc)
        self.updated_at = updated_at or datetime.now(timezone.utc)
        self.last_used_at = last_used_at
        self.last_error = last_error

    def is_expired(self) -> bool:
        """True if the access token expires in less than 5 minutes."""
        now = datetime.now(timezone.utc)
        expires = self.expires_at
        # Motor returns naive UTC datetimes from MongoDB — normalise to aware.
        if expires.tzinfo is None:
            expires = expires.replace(tzinfo=timezone.utc)
        return now >= expires - timedelta(minutes=5)

    def is_usable(self) -> bool:
        """True if the token is ACTIVE and not expired."""
        return self.status == GoogleTokenStatus.ACTIVE and not self.is_expired()

    def to_dict(self) -> dict:
        return {
            "_id": self._id,
            "company_id": self.company_id,
            "user_id": self.user_id,
            "connection_type": self.connection_type.value,
            "status": self.status.value,
            "access_token": self.access_token,
            "refresh_token": self.refresh_token,
            "token_type": self.token_type,
            "expires_at": self.expires_at,
            "google_account_name": self.google_account_name,
            "google_account_email": self.google_account_email,
            "scopes": self.scopes,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "last_used_at": self.last_used_at,
            "last_error": self.last_error,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "GoogleTokenModel":
        return cls(
            _id=data.get("_id"),
            company_id=data["company_id"],
            user_id=data["user_id"],
            connection_type=GoogleConnectionType(data["connection_type"]),
            status=GoogleTokenStatus(data.get("status", GoogleTokenStatus.ACTIVE.value)),
            access_token=data["access_token"],
            refresh_token=data.get("refresh_token"),
            token_type=data.get("token_type", "Bearer"),
            expires_at=data["expires_at"],
            google_account_name=data.get("google_account_name"),
            google_account_email=data.get("google_account_email"),
            scopes=data.get("scopes", []),
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at"),
            last_used_at=data.get("last_used_at"),
            last_error=data.get("last_error"),
        )
