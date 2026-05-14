from motor.motor_asyncio import AsyncIOMotorDatabase

from app.repositories.UserRepository import UserRepository
from app.models.User import UserStatus
from app.core.Security import verify_password, create_access_token
from app.dto.LoginDto import LoginRequest, LoginResponse
from app.core.exceptions import InvalidCredentialsError, AccountNotActiveError


async def login(payload: LoginRequest, db: AsyncIOMotorDatabase) -> LoginResponse:

    user_repo = UserRepository(db)

    # ──────────────────────────────────────────────
    # Find user by email
    # ──────────────────────────────────────────────
    user = await user_repo.find_by_email(payload.email)
    if user is None:
        raise InvalidCredentialsError("Invalid email or password")

    # ──────────────────────────────────────────────
    # Verify password
    # ──────────────────────────────────────────────
    if not verify_password(payload.password, user.hashed_password):
        raise InvalidCredentialsError("Invalid email or password")

    # ──────────────────────────────────────────────
    # Check account is active
    # ──────────────────────────────────────────────
    if user.status != UserStatus.ACTIVE:
        raise AccountNotActiveError("Account is not active. Please verify your email first")

    # ──────────────────────────────────────────────
    # Update last login
    # ──────────────────────────────────────────────
    await user_repo.update_last_login(str(user._id))

    # ──────────────────────────────────────────────
    # Return JWT
    # ──────────────────────────────────────────────
    access_token = create_access_token(
        user_id=str(user._id),
        email=user.user_email
    )

    return LoginResponse(
        message="Login successful.",
        access_token=access_token,
        token_type="bearer"
    )
