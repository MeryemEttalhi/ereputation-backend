from motor.motor_asyncio import AsyncIOMotorDatabase

from app.repositories.UserRepository import UserRepository
from app.repositories.EmailVerificationRepository import EmailVerificationRepository
from app.models.EmailVerification import EmailVerificationModel
from app.services.EmailService import send_otp_email
from app.utils.otpUtils import generate_otp
from app.dto.RegisterDto import SendOtpRequest, SendOtpResponse
from app.core.exceptions import UserNotFoundError, EmailSendError


async def register_send_otp(payload: SendOtpRequest, db: AsyncIOMotorDatabase) -> SendOtpResponse:

    user_repo = UserRepository(db)
    verification_repo = EmailVerificationRepository(db)

    # ──────────────────────────────────────────────
    # Find user by email
    # ──────────────────────────────────────────────
    user = await user_repo.find_by_email(payload.email)
    if user is None:
        raise UserNotFoundError("No account found with this email")

    # ──────────────────────────────────────────────
    # Delete old OTP codes and generate a new one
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
        raise EmailSendError("Failed to send verification email. Please try again")

    return SendOtpResponse(message="Verification code sent to your email.")
