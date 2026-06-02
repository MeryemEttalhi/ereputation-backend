from fastapi import APIRouter, Depends, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.database import get_database
from app.controllers.LoginController import LoginController
from app.dto.LoginDto import LoginRequest, LoginResponse
from app.core.exceptions import InvalidCredentialsError, AccountNotActiveError

router = APIRouter(prefix="/auth", tags=["Authentication — Session"])


@router.post(
    "/login",
    response_model=LoginResponse,
    summary="Create an authenticated session",
    responses={
        401: {"description": "Invalid email or password"},
        403: {"description": "Account is not active"},
    },
)
async def create_session(
    payload: LoginRequest,
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> LoginResponse:
    """
    Authenticate with email and password.
    Returns a JWT bearer token on success.
    """
    try:
        return await LoginController(db).login(payload)
    except InvalidCredentialsError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))
    except AccountNotActiveError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))
