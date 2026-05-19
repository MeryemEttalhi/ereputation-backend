from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict

from app.models.Store import StoreModel


# ──────────────────────────────────────────────
# CREATE — frontend sends this
# ──────────────────────────────────────────────

class CreateStoreRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    name: str = Field(..., min_length=2, max_length=100)
    address: Optional[str] = None
    country: Optional[str] = None
    phone: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    google_location_id: Optional[str] = None    # Phase 2 : link to Google Business


# ──────────────────────────────────────────────
# RESPONSE — what the API returns
# ──────────────────────────────────────────────

class StoreResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: str
    company_id: str
    name: str
    address: Optional[str]
    country: Optional[str]
    phone: Optional[str]
    latitude: Optional[float]
    longitude: Optional[float]
    average_rating: float
    total_reviews: int
    google_location_id: Optional[str]
    created_at: datetime

    @classmethod
    def from_model(cls, store: StoreModel) -> "StoreResponse":
        """Convert StoreModel to StoreResponse — ObjectId fields become strings"""
        return cls(
            id=str(store._id),
            company_id=str(store.company_id),
            name=store.name,
            address=store.address,
            country=store.country,
            phone=store.phone,
            latitude=store.latitude,
            longitude=store.longitude,
            average_rating=store.average_rating,
            total_reviews=store.total_reviews,
            google_location_id=store.google_location_id,
            created_at=store.created_at,
        )
