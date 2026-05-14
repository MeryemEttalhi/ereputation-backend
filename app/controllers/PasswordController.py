from motor.motor_asyncio import AsyncIOMotorDatabase

from app.services.password.ForgotPasswordService import forgot_password
from app.services.password.ResetPasswordService import reset_password


class PasswordController:

    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db

    async def forgot_password(self, payload):
        return await forgot_password(payload, self.db)

    async def reset_password(self, payload):
        return await reset_password(payload, self.db)
