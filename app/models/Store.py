from datetime import datetime
from typing import Optional
from bson import ObjectId


class StoreModel:
    """
    MongoDB Collection : stores
    Represents a physical location linked to a Company.
    google_location_id is the key to connect Google Business API later.
    """

    def __init__(
        self,
        company_id: ObjectId,
        name: str,
        address: Optional[str] = None,
        country: Optional[str] = None,
        phone: Optional[str] = None,
        latitude: Optional[float] = None,
        longitude: Optional[float] = None,
        average_rating: float = 0.0,
        total_reviews: int = 0,
        google_location_id: Optional[str] = None,
        created_at: Optional[datetime] = None,
        _id: Optional[ObjectId] = None,
    ):
        self._id = _id or ObjectId()
        self.company_id = company_id
        self.name = name
        self.address = address
        self.country = country
        self.phone = phone
        self.latitude = latitude
        self.longitude = longitude
        self.average_rating = average_rating
        self.total_reviews = total_reviews
        self.google_location_id = google_location_id        # Phase 2 : Google Business link
        self.created_at = created_at or datetime.utcnow()

    def to_dict(self) -> dict:
        """Convert StoreModel to dictionary to save in MongoDB"""
        return {
            "_id": self._id,
            "company_id": self.company_id,
            "name": self.name,
            "address": self.address,
            "country": self.country,
            "phone": self.phone,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "average_rating": self.average_rating,
            "total_reviews": self.total_reviews,
            "google_location_id": self.google_location_id,
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "StoreModel":
        """Convert MongoDB dictionary to StoreModel"""
        return cls(
            _id=data.get("_id"),
            company_id=data["company_id"],
            name=data["name"],
            address=data.get("address"),
            country=data.get("country"),
            phone=data.get("phone"),
            latitude=data.get("latitude"),
            longitude=data.get("longitude"),
            average_rating=data.get("average_rating", 0.0),
            total_reviews=data.get("total_reviews", 0),
            google_location_id=data.get("google_location_id"),
            created_at=data.get("created_at"),
        )
