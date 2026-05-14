from fastapi import APIRouter, Depends, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.database import get_database
from app.controllers.LoginController import LoginController
from app.dto.LoginDto import LoginRequest, LoginResponse
from app.core.exceptions import InvalidCredentialsError, AccountNotActiveError

router = APIRouter(prefix="/auth", tags=["Authentication"])


async def get_login_controller(
    db: AsyncIOMotorDatabase = Depends(get_database)
) -> LoginController:
    return LoginController(db)


@router.post(
    "/login",
    response_model=LoginResponse,
    summary="Login - Enter email and password"
)
async def login(
    payload: LoginRequest,
    controller: LoginController = Depends(get_login_controller)
) -> LoginResponse:
    """
    Login :
    - Enter email and password
    - Returns JWT token if credentials are valid
    """
    try:
        return await controller.login(payload)
    except InvalidCredentialsError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))
    except AccountNotActiveError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))
