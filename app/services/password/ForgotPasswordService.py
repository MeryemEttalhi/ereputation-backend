from motor.motor_asyncio import AsyncIOMotorDatabase

from app.repositories.UserRepository import UserRepository
from app.repositories.EmailVerificationRepository import EmailVerificationRepository
from app.models.EmailVerification import EmailVerificationModel
from app.models.User import UserStatus
from app.services.EmailService import send_otp_email
from app.utils.otpUtils import generate_otp
from app.dto.PasswordDto import ForgotPasswordRequest, ForgotPasswordResponse
from app.core.exceptions import UserNotFoundError, AccountNotActiveError, EmailSendError


async def forgot_password(payload: ForgotPasswordRequest, db: AsyncIOMotorDatabase) -> ForgotPasswordResponse:

    user_repo = UserRepository(db)
    verification_repo = EmailVerificationRepository(db)

    # ──────────────────────────────────────────────
    # Find user by email
    # ──────────────────────────────────────────────
    user = await user_repo.find_by_email(payload.email)
    if user is None:
        raise UserNotFoundError("No account found with this email")

    # ──────────────────────────────────────────────
    # Check account is active
    # ──────────────────────────────────────────────
    if user.status != UserStatus.ACTIVE:
        raise AccountNotActiveError("Account is not active. Please verify your email first")

    # ──────────────────────────────────────────────
    # Delete old OTPs and generate a new one
    # ──────────────────────────────────────────────
    await verification_repo.delete_by_user_id(str(user._id))

    otp_code = generate_otp()
    verification = EmailVerificationModel(
        user_id=user._id,
        verification_code=otp_code,
    )
    await verification_repo.create(verification)

    # ──────────────────────────────────────────────
    # Send OTP email
    # ──────────────────────────────────────────────
    email_sent = await send_otp_email(payload.email, otp_code)
    if not email_sent:
        raise EmailSendError("Failed to send reset email. Please try again")

    return ForgotPasswordResponse(
        message="Password reset code sent to your email."
    )
