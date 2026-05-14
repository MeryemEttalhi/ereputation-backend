from fastapi_mail import FastMail, MessageSchema, MessageType
from app.core.EmailConfig import email_conf


async def send_otp_email(to_email: str, otp_code: str) -> bool:
    """
    Send OTP verification email to the user.
    Returns True if sent successfully, False if failed.
    """
    try:
        # Email content
        message = MessageSchema(
            subject="Your verification code - E-Reputation",
            recipients=[to_email],
            body=f"""
                    Hello,
                    Your verification code is : {otp_code}
                    This code expires in 10 minutes.
                    If you did not request this code, please ignore this email.
                    E-Reputation Platform
            """,
            subtype=MessageType.plain  
        )

        # Send email
        mail = FastMail(email_conf)
        await mail.send_message(message)

        print(f"✅ OTP email sent to {to_email}")
        return True

    except Exception as e:
        print(f"❌ Failed to send OTP email : {str(e)}")
        return False