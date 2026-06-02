from fastapi import APIRouter, Depends, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.database import get_database
from app.core.Dependencies import get_current_user
from app.controllers.StoreController import StoreController
from app.controllers.ReviewController import ReviewController
from app.dto.StoreDto import StoreResponse
from app.dto.ReviewDto import ReviewResponse
from app.models.User import UserModel

router = APIRouter(prefix="/dev", tags=["Dev — Mock Data"])


@router.post(
    "/seed/stores/{company_id}",
    response_model=list[StoreResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Seed mock stores for a company",
    responses={
        403: {"description": "Access denied to this company"},
    },
)
async def seed_stores(
    company_id: str,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: UserModel = Depends(get_current_user),
) -> list[StoreResponse]:
    """
    Insert 3 mock stores for the given company.
    Dev/test only — never exposed in production (requires settings.DEBUG=True).
    """
    # TECH DEBT: ownership check belongs in StoreController, not here.
    # To fix in a dedicated controller refactoring pass.
    if str(current_user.company_id) != company_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied to this company",
        )
    return await StoreController(db).seed_stores(company_id)


@router.post(
    "/seed/reviews/{store_id}",
    response_model=list[ReviewResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Seed mock reviews for a store",
)
async def seed_reviews(
    store_id: str,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: UserModel = Depends(get_current_user),
) -> list[ReviewResponse]:
    """
    Insert 5 mock reviews for the given store.
    Dev/test only — never exposed in production (requires settings.DEBUG=True).
    """
    return await ReviewController(db).seed_reviews(store_id)
