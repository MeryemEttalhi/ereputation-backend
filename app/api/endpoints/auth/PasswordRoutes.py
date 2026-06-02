from fastapi import APIRouter, Depends, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.database import get_database
from app.controllers.PasswordController import PasswordController
from app.dto.PasswordDto import (
    ForgotPasswordRequest, ForgotPasswordResponse,
    ResetPasswordRequest, ResetPasswordResponse,
)
from app.core.exceptions import (
    UserNotFoundError,
    AccountNotActiveError,
    EmailSendError,
    InvalidOTPError,
    ExpiredOTPError,
    OTPAlreadyUsedError,
)

router = APIRouter(prefix="/auth", tags=["Authentication — Password"])


@router.post(
    "/forgot-password",
    response_model=ForgotPasswordResponse,
    summary="Request a password reset OTP",
    responses={
        404: {"description": "User not found"},
        403: {"description": "Account is not active"},
        500: {"description": "Failed to send reset email"},
    },
)
async def request_password_reset(
    payload: ForgotPasswordRequest,
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> ForgotPasswordResponse:
    """
    Send a 6-digit reset OTP to the user's email.
    The OTP is required to call POST /auth/reset-password.
    """
    try:
        return await PasswordController(db).forgot_password(payload)
    except UserNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except AccountNotActiveError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))
    except EmailSendError as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.post(
    "/reset-password",
    response_model=ResetPasswordResponse,
    summary="Reset password using OTP",
    responses={
        400: {"description": "OTP expired, invalid, or already used"},
        404: {"description": "User not found"},
    },
)
async def reset_password(
    payload: ResetPasswordRequest,
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> ResetPasswordResponse:
    """
    Apply a new password using the OTP received via POST /auth/forgot-password.
    The OTP is single-use and expires after 10 minutes.
    """
    try:
        return await PasswordController(db).reset_password(payload)
    except UserNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except OTPAlreadyUsedError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except ExpiredOTPError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except InvalidOTPError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
