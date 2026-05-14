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

router = APIRouter(prefix="/password", tags=["Password"])


async def get_password_controller(
    db: AsyncIOMotorDatabase = Depends(get_database)
) -> PasswordController:
    return PasswordController(db)


@router.post(
    "/forgot",
    response_model=ForgotPasswordResponse,
    summary="Forgot Password - Send reset code to email"
)
async def forgot_password(
    payload: ForgotPasswordRequest,
    controller: PasswordController = Depends(get_password_controller)
) -> ForgotPasswordResponse:
    """
    Forgot password :
    - Enter email
    - Reset code sent to email
    """
    try:
        return await controller.forgot_password(payload)
    except UserNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except AccountNotActiveError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))
    except EmailSendError as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.post(
    "/reset",
    response_model=ResetPasswordResponse,
    summary="Reset Password - Enter code and new password"
)
async def reset_password(
    payload: ResetPasswordRequest,
    controller: PasswordController = Depends(get_password_controller)
) -> ResetPasswordResponse:
    """
    Reset password :
    - Enter email, OTP code, new password and confirm password
    - Password updated
    """
    try:
        return await controller.reset_password(payload)
    except UserNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except OTPAlreadyUsedError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except ExpiredOTPError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except InvalidOTPError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
