from datetime import datetime, timedelta
from typing import Optional

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.Config import settings


# ──────────────────────────────────────────────
# Password hashing
# ──────────────────────────────────────────────

# bcrypt context for password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(plain_password: str) -> str:
    """Convert plain password to bcrypt hash"""
    return pwd_context.hash(plain_password)


# login 
def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Check if plain password matches the bcrypt hash"""
    return pwd_context.verify(plain_password, hashed_password)


# ──────────────────────────────────────────────
# JWT Token
# ──────────────────────────────────────────────

def create_access_token(user_id: str, email: str) -> str:
    """
    Generate a signed JWT token containing user_id and email.
    Token expires after ACCESS_TOKEN_EXPIRE_MINUTES minutes.
    """
    expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    payload = {
        "sub": user_id,    # subject → unique user identifier
        "email": email,    # user email
        "exp": expire,     # expiration date
        "iat": datetime.utcnow(),  # issued at
    }

    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_access_token(token: str) -> Optional[dict]:
    """
    Decode and validate a JWT token.
    Returns the payload if valid, None if invalid or expired.
    """
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )
        return payload
    except JWTError:
        return None