from fastapi import APIRouter, Depends, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.database import get_database
from app.core.Dependencies import get_current_user
from app.controllers.StoreController import StoreController
from app.dto.StoreDto import StoreResponse
from app.models.User import UserModel

router = APIRouter(prefix="/companies", tags=["Stores"])


@router.get(
    "/{company_id}/stores",
    response_model=list[StoreResponse],
    summary="List all stores for a company",
    responses={
        403: {"description": "Access denied to this company"},
    },
)
async def list_company_stores(
    company_id: str,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: UserModel = Depends(get_current_user),
) -> list[StoreResponse]:
    """
    Return all stores belonging to the given company.
    Only the authenticated user's own company is accessible.
    """
    # TECH DEBT: ownership check belongs in StoreController, not here.
    # To fix in a dedicated controller refactoring pass.
    if str(current_user.company_id) != company_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied to this company",
        )
    return await StoreController(db).list_stores(company_id)
