from motor.motor_asyncio import AsyncIOMotorDatabase

from app.services.LoginService import login


class LoginController:

    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db

    async def login(self, payload):
        return await login(payload, self.db)
