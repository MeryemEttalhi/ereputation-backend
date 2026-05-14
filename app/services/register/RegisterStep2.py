from motor.motor_asyncio import AsyncIOMotorDatabase

from app.repositories.UserRepository import UserRepository
from app.repositories.EmailVerificationRepository import EmailVerificationRepository
from app.core.Security import create_access_token
from app.dto.RegisterDto import VerifyEmailRequest, VerifyEmailResponse
from app.core.exceptions import UserNotFoundError, InvalidOTPError, ExpiredOTPError


async def register_step2(payload: VerifyEmailRequest, db: AsyncIOMotorDatabase) -> VerifyEmailResponse:

    user_repo = UserRepository(db)
    verification_repo = EmailVerificationRepository(db)

    # ──────────────────────────────────────────────
    # Find user by email
    # ──────────────────────────────────────────────
    user = await user_repo.find_by_email(payload.email)
    if user is None:
        raise UserNotFoundError("No account found with this email")

    user_id = str(user._id)

    # ──────────────────────────────────────────────
    # Find OTP in MongoDB
    # ──────────────────────────────────────────────
    verification = await verification_repo.find_by_user_id(user_id)
    if verification is None:
        raise InvalidOTPError("No verification code found. Please request a new one")

    # ──────────────────────────────────────────────
    # Validate OTP code
    # ──────────────────────────────────────────────
    if not verification.is_valid(payload.otp_code):
        if verification.is_expired():
            raise ExpiredOTPError("Verification code has expired. Please request a new one")
        raise InvalidOTPError("Invalid verification code")

    # ──────────────────────────────────────────────
    # Mark OTP as used + activate account
    # ──────────────────────────────────────────────
    await verification_repo.mark_as_used(str(verification._id))
    await user_repo.activate_account(user_id)

    # ──────────────────────────────────────────────
    # Return JWT
    # ──────────────────────────────────────────────
    access_token = create_access_token(
        user_id=user_id,
        email=user.user_email
    )

    return VerifyEmailResponse(
        message="Email verified. Account activated.",
        access_token=access_token,
        token_type="bearer"
    )
