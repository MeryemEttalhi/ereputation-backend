from fastapi import APIRouter, Depends, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.database import get_database
from app.controllers.RegisterController import RegisterController
from app.dto.RegisterDto import (
    RegisterRequest, RegisterResponse,
    VerifyEmailRequest, VerifyEmailResponse,
    SendOtpRequest, SendOtpResponse,
)
from app.core.exceptions import (
    EmailAlreadyExistsError,
    InvalidOTPError,
    ExpiredOTPError,
    UserNotFoundError,
    EmailSendError,
)

router = APIRouter(prefix="/register", tags=["Register"])


# ──────────────────────────────────────────────
# Dependency injection
# ──────────────────────────────────────────────

async def get_register_controller(
    db: AsyncIOMotorDatabase = Depends(get_database)
) -> RegisterController:
    return RegisterController(db)


# ──────────────────────────────────────────────
# Endpoints
# ──────────────────────────────────────────────

@router.post(
    "/register",
    response_model=RegisterResponse,
    status_code=201,
    summary="Register - Full registration form"
)
async def register(
    payload: RegisterRequest,
    controller: RegisterController = Depends(get_register_controller)
) -> RegisterResponse:
    """
    Create account :
    - Enter first name, last name, email, role, phone, password
    - Enter company name, country, address
    - OTP sent to email
    """
    try:
        return await controller.register(payload)
    except EmailAlreadyExistsError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    except EmailSendError as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.post(
    "/verify-email",
    response_model=VerifyEmailResponse,
    summary="Verify Email - Enter email + OTP code"
)
async def verify_email(
    payload: VerifyEmailRequest,
    controller: RegisterController = Depends(get_register_controller)
) -> VerifyEmailResponse:
    """
    Verify email :
    - Enter email and OTP code received by email
    - Account activated, JWT token returned
    """
    try:
        return await controller.verify_email(payload)
    except UserNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ExpiredOTPError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except InvalidOTPError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post(
    "/send-email-otp",
    response_model=SendOtpResponse,
    summary="Send Email OTP - Resend verification code"
)
async def send_email_otp(
    payload: SendOtpRequest,
    controller: RegisterController = Depends(get_register_controller)
) -> SendOtpResponse:
    """
    Resend OTP :
    - Enter email
    - New verification code sent to email
    """
    try:
        return await controller.send_email_otp(payload)
    except UserNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except EmailSendError as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))
