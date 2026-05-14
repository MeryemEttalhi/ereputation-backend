from motor.motor_asyncio import AsyncIOMotorDatabase

from app.models.User import UserModel, UserStatus
from app.models.Company import CompanyModel
from app.models.EmailVerification import EmailVerificationModel
from app.repositories.UserRepository import UserRepository
from app.repositories.CompanyRepository import CompanyRepository
from app.repositories.EmailVerificationRepository import EmailVerificationRepository
from app.core.Security import hash_password
from app.services.EmailService import send_otp_email
from app.utils.otpUtils import generate_otp
from app.dto.RegisterDto import RegisterRequest, RegisterResponse
from app.core.exceptions import EmailAlreadyExistsError, EmailSendError


async def register_step1(payload: RegisterRequest, db: AsyncIOMotorDatabase) -> RegisterResponse:

    user_repo = UserRepository(db)
    company_repo = CompanyRepository(db)
    verification_repo = EmailVerificationRepository(db)

    # ──────────────────────────────────────────────
    # Check if user email already exists
    # ──────────────────────────────────────────────
    if await user_repo.email_exists(payload.email):
        raise EmailAlreadyExistsError("An account with this email already exists")

    # ──────────────────────────────────────────────
    # Create company
    # ──────────────────────────────────────────────
    company = CompanyModel(
        name=payload.company_name,
        country=payload.company_country,
        address=payload.company_address,
    )
    await company_repo.create(company)

    # ──────────────────────────────────────────────
    # Hash password and create user
    # ──────────────────────────────────────────────
    hashed = hash_password(payload.password)
    user = UserModel(
        first_name=payload.first_name,
        last_name=payload.last_name,
        user_email=payload.email,
        role=payload.role,
        phone=payload.phone,
        company_id=company._id,
        hashed_password=hashed,
        status=UserStatus.PENDING,
        email_verified=False,
    )
    await user_repo.create(user)

    # ──────────────────────────────────────────────
    # Generate OTP and save in MongoDB
    # ──────────────────────────────────────────────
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

    return RegisterResponse(
        message="Account created. Check your email for the verification code.",
        user_id=str(user._id)
    )
