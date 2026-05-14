from typing import Optional
from pydantic import BaseModel, EmailStr, Field


# ──────────────────────────────────────────────
# REGISTER - Formulaire complet
# ──────────────────────────────────────────────

class RegisterRequest(BaseModel):
    first_name: str = Field(..., min_length=2, max_length=50)
    last_name: str = Field(..., min_length=2, max_length=50)
    email: EmailStr
    role: str = Field(..., min_length=2, max_length=50)
    phone: Optional[str] = None
    password: str = Field(..., min_length=8)

    company_name: str = Field(..., min_length=2, max_length=100)
    company_country: Optional[str] = None
    company_address: Optional[str] = None


class RegisterResponse(BaseModel):
    message: str
    user_id: str


# ──────────────────────────────────────────────
# VERIFY EMAIL - Email + code OTP
# ──────────────────────────────────────────────

class VerifyEmailRequest(BaseModel):
    email: EmailStr
    otp_code: str = Field(..., min_length=6, max_length=6)


class VerifyEmailResponse(BaseModel):
    message: str
    access_token: str
    token_type: str = "bearer"


# ──────────────────────────────────────────────
# SEND EMAIL OTP - Email seulement
# ──────────────────────────────────────────────

class SendOtpRequest(BaseModel):
    email: EmailStr


class SendOtpResponse(BaseModel):
    message: str
