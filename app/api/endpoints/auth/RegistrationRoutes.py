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

router = APIRouter(prefix="/auth", tags=["Authentication — Registration"])


@router.post(
    "/register",
    response_model=RegisterResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new account",
    responses={
        409: {"description": "Email already registered"},
        500: {"description": "Failed to send verification email"},
    },
)
async def create_account(
    payload: RegisterRequest,
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> RegisterResponse:
    """
    Create a new user and company account.
    Sends a 6-digit OTP to the provided email for verification.
    """
    try:
        return await RegisterController(db).register(payload)
    except EmailAlreadyExistsError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    except EmailSendError as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.post(
    "/verify-email",
    response_model=VerifyEmailResponse,
    summary="Verify email address with OTP",
    responses={
        400: {"description": "OTP expired or invalid"},
        404: {"description": "User not found"},
    },
)
async def verify_email(
    payload: VerifyEmailRequest,
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> VerifyEmailResponse:
    """
    Validate the OTP sent to the user's email.
    On success, activates the account and returns a JWT token.
    """
    try:
        return await RegisterController(db).verify_email(payload)
    except UserNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ExpiredOTPError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except InvalidOTPError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post(
    "/resend-verification-otp",
    response_model=SendOtpResponse,
    summary="Resend email verification OTP",
    responses={
        404: {"description": "User not found"},
        500: {"description": "Failed to send verification email"},
    },
)
async def resend_verification_otp(
    payload: SendOtpRequest,
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> SendOtpResponse:
    """
    Resend the 6-digit verification OTP to the user's email.
    Use when the original OTP has expired or was not received.
    """
    try:
        return await RegisterController(db).send_email_otp(payload)
    except UserNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except EmailSendError as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))
