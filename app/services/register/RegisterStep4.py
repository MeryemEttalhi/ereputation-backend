from motor.motor_asyncio import AsyncIOMotorDatabase

from app.repositories.UserRepository import UserRepository
from app.core.Session import get_session, delete_session
from app.core.Security import hash_password, create_access_token
from app.dto.RegisterDto import Step4Request, Step4Response
from app.core.exceptions import SessionNotFoundError, UserNotFoundError, EmailNotVerifiedError


async def register_step4(payload: Step4Request, db: AsyncIOMotorDatabase) -> Step4Response:
    """
    Step 4 : Hash password, activate account and generate JWT token.
    Deletes session after completion.
    """

    user_repo = UserRepository(db)

    # ──────────────────────────────────────────────
    # Get user_id from session
    # ──────────────────────────────────────────────
    user_id = get_session(payload.session_token)
    if user_id is None:
        raise SessionNotFoundError("Invalid or expired session. Please start from step 1")

    # ──────────────────────────────────────────────
    # Get user from MongoDB
    # ──────────────────────────────────────────────
    user = await user_repo.find_by_id(user_id)
    if user is None:
        raise UserNotFoundError("User not found")

    # ──────────────────────────────────────────────
    # Check email is verified before setting password
    # ──────────────────────────────────────────────
    if not user.email_verified:
        raise EmailNotVerifiedError("Email not verified. Please complete step 3 first")

    # ──────────────────────────────────────────────
    # Hash password and activate account
    # ──────────────────────────────────────────────
    hashed = hash_password(payload.password)
    await user_repo.update_password(user_id, hashed)

    # ──────────────────────────────────────────────
    # Delete session - registration complete
    # ──────────────────────────────────────────────
    delete_session(payload.session_token)

    # ──────────────────────────────────────────────
    # Generate JWT token
    # ──────────────────────────────────────────────
    access_token = create_access_token(
        user_id=user_id,
        email=user.user_email
    )

    return Step4Response(
        message="Account created successfully",
        access_token=access_token,
        token_type="bearer"
    )