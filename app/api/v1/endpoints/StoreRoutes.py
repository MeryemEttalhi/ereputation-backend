from fastapi import APIRouter, Depends, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.database import get_database
from app.core.Dependencies import get_current_user
from app.controllers.StoreController import StoreController
from app.dto.StoreDto import StoreResponse
from app.models.User import UserModel

router = APIRouter(prefix="/stores", tags=["Stores"])


@router.post(
    "/seed/{company_id}",
    response_model=list[StoreResponse],
    status_code=201,
    summary="Seed mock stores for a company"
)
async def seed_stores(
    company_id: str,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: UserModel = Depends(get_current_user),
) -> list[StoreResponse]:
    if str(current_user.company_id) != company_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied to this company"
        )
    controller = StoreController(db)
    return await controller.seed_stores(company_id)


@router.get(
    "/{company_id}",
    response_model=list[StoreResponse],
    summary="List all stores for a company"
)
async def list_stores(
    company_id: str,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: UserModel = Depends(get_current_user),
) -> list[StoreResponse]:
    if str(current_user.company_id) != company_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied to this company"
        )
    controller = StoreController(db)
    return await controller.list_stores(company_id)


@router.get(
    "/{store_id}/detail",
    response_model=StoreResponse,
    summary="Get a store by ID"
)
async def retrieve_store(
    store_id: str,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: UserModel = Depends(get_current_user),
) -> StoreResponse:
    controller = StoreController(db)
    return await controller.retrieve_store(store_id)
