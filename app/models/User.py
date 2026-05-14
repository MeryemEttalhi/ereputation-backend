from datetime import datetime
from typing import Optional
from bson import ObjectId


class UserStatus(str):
    PENDING = "pending"      # step 1 done, email not verified yet
    VERIFIED = "verified"    # OTP verified, password not set yet
    ACTIVE = "active"        # account complete, can login
    INACTIVE = "inactive"    # account disabled


class UserModel:
    """
    MongoDB Collection : users
    Fields : id_user, company_id, first_name, last_name, user_email,
             phone, password, role, email_verified, status,
             last_login, created_at, updated_at
    """

    def __init__(
        self,
        first_name: str,
        last_name: str,
        user_email: str,
        role: str,                               # free string, handled by frontend
        phone: Optional[str] = None,
        company_id: Optional[ObjectId] = None,
        hashed_password: Optional[str] = None,
        email_verified: bool = False,
        status: str = UserStatus.PENDING,
        last_login: Optional[datetime] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None,
        _id: Optional[ObjectId] = None,
    ):
        self._id = _id or ObjectId()             # auto-generated MongoDB ID
        self.company_id = company_id
        self.first_name = first_name
        self.last_name = last_name
        self.user_email = user_email.lower()     # always stored in lowercase
        self.phone = phone
        self.hashed_password = hashed_password
        self.role = role
        self.email_verified = email_verified
        self.status = status
        self.last_login = last_login
        self.created_at = created_at or datetime.utcnow()
        self.updated_at = updated_at or datetime.utcnow()

    def to_dict(self) -> dict:
        """Convert UserModel to dictionary to save in MongoDB"""
        return {
            "_id": self._id,
            "company_id": self.company_id,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "user_email": self.user_email,
            "phone": self.phone,
            "hashed_password": self.hashed_password,
            "role": self.role,
            "email_verified": self.email_verified,
            "status": self.status,
            "last_login": self.last_login,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "UserModel":
        """Convert MongoDB dictionary to UserModel"""
        return cls(
            _id=data.get("_id"),
            company_id=data.get("company_id"),
            first_name=data["first_name"],
            last_name=data["last_name"],
            user_email=data["user_email"],
            phone=data.get("phone"),
            hashed_password=data.get("hashed_password"),
            role=data["role"],
            email_verified=data.get("email_verified", False),
            status=data.get("status", UserStatus.PENDING),
            last_login=data.get("last_login"),
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at"),
        )
