from motor.motor_asyncio import AsyncIOMotorDatabase

from app.repositories.UserRepository import UserRepository
from app.repositories.EmailVerificationRepository import EmailVerificationRepository
from app.core.Session import get_session
from app.dto.RegisterDto import Step3Request, Step3Response
from app.core.exceptions import SessionNotFoundError, InvalidOTPError, ExpiredOTPError


async def register_step3(payload: Step3Request, db: AsyncIOMotorDatabase) -> Step3Response:
    """
    Step 3 : Verify OTP code sent by email.
    Marks email as verified and updates user status to VERIFIED.
    """

    user_repo = UserRepository(db)
    verification_repo = EmailVerificationRepository(db)

    # ──────────────────────────────────────────────
    # Get user_id from session
    # ──────────────────────────────────────────────
    user_id = get_session(payload.session_token)
    if user_id is None:
        raise SessionNotFoundError("Invalid or expired session. Please start from step 1")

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
    # Mark OTP as used
    # ──────────────────────────────────────────────
    await verification_repo.mark_as_used(str(verification._id))

    # ──────────────────────────────────────────────
    # Mark email as verified + update status to VERIFIED
    # ──────────────────────────────────────────────
    await user_repo.update_email_verified(user_id)

    return Step3Response(
        message="Email verified successfully"
    )