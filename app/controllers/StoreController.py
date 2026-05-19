from fastapi import HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.services.mock.MockStoreService import seed_mock_stores, get_stores, get_store
from app.dto.StoreDto import StoreResponse


class StoreController:

    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db

    async def seed_stores(self, company_id: str) -> list[StoreResponse]:
        stores = await seed_mock_stores(company_id, self.db)
        return [StoreResponse.from_model(s) for s in stores]

    async def list_stores(self, company_id: str) -> list[StoreResponse]:
        stores = await get_stores(company_id, self.db)
        return [StoreResponse.from_model(s) for s in stores]

    async def retrieve_store(self, store_id: str) -> StoreResponse:
        store = await get_store(store_id, self.db)
        if store is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Store not found"
            )
        return StoreResponse.from_model(store)
