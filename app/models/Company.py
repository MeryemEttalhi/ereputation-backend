from datetime import datetime
from typing import Optional
from bson import ObjectId


class CompanyModel:
    """
    MongoDB Collection : companies
    Based on diagram :
    Company {
        id_company, name, email, phone,
        address, country, logo_url, created_at
    }

    """

    def __init__(
        self,
        name: str,
        email: Optional[str] = None,
        phone: Optional[str] = None,
        address: Optional[str] = None,
        country: Optional[str] = None,
        logo_url: Optional[str] = None,
        created_at: Optional[datetime] = None,
        _id: Optional[ObjectId] = None,
    ):
        self._id = _id or ObjectId()         # auto-generated MongoDB ID
        self.name = name
        self.email = email.lower() if email else None
        self.phone = phone
        self.address = address
        self.country = country
        self.logo_url = logo_url             # added later by the user
        self.created_at = created_at or datetime.utcnow()

    def to_dict(self) -> dict:
        """Convert CompanyModel to dictionary to save in MongoDB"""
        return {
            "_id": self._id,
            "name": self.name,
            "email": self.email,
            "phone": self.phone,
            "address": self.address,
            "country": self.country,
            "logo_url": self.logo_url,
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "CompanyModel":
        """Convert MongoDB dictionary to CompanyModel"""
        return cls(
            _id=data.get("_id"),
            name=data["name"],
            email=data["email"],
            phone=data.get("phone"),
            address=data.get("address"),
            country=data.get("country"),
            logo_url=data.get("logo_url"),
            created_at=data.get("created_at"),
        )