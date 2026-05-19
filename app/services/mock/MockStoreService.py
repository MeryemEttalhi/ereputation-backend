from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.models.Store import StoreModel
from app.repositories.StoreRepository import StoreRepository

# ──────────────────────────────────────────────
# Fake stores used to seed and test without Google API
# Phase 2 : replace with GoogleBusinessService
# ──────────────────────────────────────────────

MOCK_STORES = [
    {
        "name": "Agence Paris Centre",
        "address": "12 Rue de Rivoli, 75001 Paris",
        "country": "France",
        "phone": "+33 1 42 00 00 01",
        "latitude": 48.8566,
        "longitude": 2.3522,
        "average_rating": 4.3,
        "total_reviews": 87,
        "google_location_id": "mock-location-001",
    },
    {
        "name": "Agence Lyon Part-Dieu",
        "address": "5 Place Charles Béraudier, 69003 Lyon",
        "country": "France",
        "phone": "+33 4 72 00 00 02",
        "latitude": 45.7640,
        "longitude": 4.8357,
        "average_rating": 4.1,
        "total_reviews": 54,
        "google_location_id": "mock-location-002",
    },
    {
        "name": "Agence Marseille Vieux-Port",
        "address": "3 Quai de Rive Neuve, 13007 Marseille",
        "country": "France",
        "phone": "+33 4 91 00 00 03",
        "latitude": 43.2965,
        "longitude": 5.3698,
        "average_rating": 3.8,
        "total_reviews": 41,
        "google_location_id": "mock-location-003",
    },
]


async def seed_mock_stores(company_id: str, db: AsyncIOMotorDatabase) -> list[StoreModel]:
    """
    Insert mock stores for a company if none exist yet.
    Called once during development to populate the database.
    """
    store_repo = StoreRepository(db)

    existing = await store_repo.find_by_company(company_id)
    if existing:
        return existing

    created = []
    for data in MOCK_STORES:
        store = StoreModel(
            company_id=ObjectId(company_id),
            **data,
        )
        await store_repo.create(store)
        created.append(store)

    return created


async def get_stores(company_id: str, db: AsyncIOMotorDatabase) -> list[StoreModel]:
    """Return all stores for a company"""
    store_repo = StoreRepository(db)
    return await store_repo.find_by_company(company_id)


async def get_store(store_id: str, db: AsyncIOMotorDatabase) -> StoreModel | None:
    """Return a single store by ID"""
    store_repo = StoreRepository(db)
    return await store_repo.find_by_id(store_id)
