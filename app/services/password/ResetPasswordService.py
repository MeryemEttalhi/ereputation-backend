from motor.motor_asyncio import AsyncIOMotorDatabase

from app.repositories.UserRepository import UserRepository
from app.repositories.EmailVerificationRepository import EmailVerificationRepository
from app.core.Security import hash_password
from app.dto.PasswordDto import ResetPasswordRequest, ResetPasswordResponse
from app.core.exceptions import UserNotFoundError, InvalidOTPError, ExpiredOTPError, OTPAlreadyUsedError


async def reset_password(payload: ResetPasswordRequest, db: AsyncIOMotorDatabase) -> ResetPasswordResponse:

    user_repo = UserRepository(db)
    verification_repo = EmailVerificationRepository(db)

    # ──────────────────────────────────────────────
    # Find user by email
    # ──────────────────────────────────────────────
    user = await user_repo.find_by_email(payload.email)
    if user is None:
        raise UserNotFoundError("No account found with this email")

    # ──────────────────────────────────────────────
    # Find OTP in MongoDB
    # ──────────────────────────────────────────────
    verification = await verification_repo.find_by_user_id(str(user._id))
    if verification is None:
        raise InvalidOTPError("No reset code found. Please request a new one")

    # ──────────────────────────────────────────────
    # Validate OTP : not used, not expired, correct code
    # ──────────────────────────────────────────────
    if verification.used:
        raise OTPAlreadyUsedError("Reset code has already been used. Please request a new one")

    if verification.is_expired():
        raise ExpiredOTPError("Reset code has expired. Please request a new one")

    if verification.verification_code != payload.otp_code:
        raise InvalidOTPError("Invalid reset code")

    # ──────────────────────────────────────────────
    # Mark OTP as used and update password
    # ──────────────────────────────────────────────
    await verification_repo.mark_as_used(str(verification._id))

    hashed = hash_password(payload.new_password)
    await user_repo.update_password(str(user._id), hashed)

    return ResetPasswordResponse(
        message="Password reset successfully."
    )
