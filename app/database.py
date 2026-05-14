from motor.motor_asyncio import AsyncIOMotorClient
from app.core.Config import settings

client = AsyncIOMotorClient(settings.MONGO_URL)
db = client[settings.DB_NAME]

async def get_database():
    return db