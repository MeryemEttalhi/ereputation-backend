from datetime import datetime, timedelta
from typing import Optional
from bson import ObjectId


OTP_EXPIRE_MINUTES = 10  # OTP code expires after 10 minutes


class EmailVerificationModel:
    """
    MongoDB Collection : email_verifications
    Based on diagram :
    EmailVerification {
        id_code, user_id, verification_code, expires_at, used
    }

    - Created at step 2 (when user enters his email)
    - Verified at step 3 (when user enters the OTP code)
    - Marked used=True after successful verification
    """

    def __init__(
        self,
        user_id: ObjectId,
        verification_code: str,
        expires_at: Optional[datetime] = None,
        used: bool = False,
        created_at: Optional[datetime] = None,
        _id: Optional[ObjectId] = None,
    ):
        self._id = _id or ObjectId()                                              # auto-generated MongoDB ID
        self.user_id = user_id                                                    # reference to the user
        self.verification_code = verification_code                                # 6-digit OTP code
        self.expires_at = expires_at or datetime.utcnow() + timedelta(minutes=OTP_EXPIRE_MINUTES)  # expires in 10 min
        self.used = used                                                          # False by default, True after verification
        self.created_at = created_at or datetime.utcnow()

    def is_expired(self) -> bool:
        """Check if the OTP code has expired"""
        return datetime.utcnow() > self.expires_at

    def is_valid(self, code: str) -> bool:
        """
        Check if the OTP code is valid :
        - code matches
        - not expired
        - not already used
        """
        return (
            self.verification_code == code
            and not self.is_expired()
            and not self.used
        )

    def to_dict(self) -> dict:
        """Convert EmailVerificationModel to dictionary to save in MongoDB"""
        return {
            "_id": self._id,
            "user_id": self.user_id,
            "verification_code": self.verification_code,
            "expires_at": self.expires_at,
            "used": self.used,
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "EmailVerificationModel":
        """Convert MongoDB dictionary to EmailVerificationModel"""
        return cls(
            _id=data.get("_id"),
            user_id=data["user_id"],
            verification_code=data["verification_code"],
            expires_at=data.get("expires_at"),
            used=data.get("used", False),
            created_at=data.get("created_at"),
        )