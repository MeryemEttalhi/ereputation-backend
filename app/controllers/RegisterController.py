from motor.motor_asyncio import AsyncIOMotorDatabase

from app.services.register.RegisterStep1 import register_step1
from app.services.register.RegisterStep2 import register_step2
from app.services.register.RegisterSendOtp import register_send_otp


class RegisterController:

    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db

    async def register(self, payload):
        return await register_step1(payload, self.db)

    async def verify_email(self, payload):
        return await register_step2(payload, self.db)

    async def send_email_otp(self, payload):
        return await register_send_otp(payload, self.db)
