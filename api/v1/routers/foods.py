from fastapi import APIRouter, Depends, Query, Path, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from app.db.database import get_db
from app.services.food_service import FoodService
from app.schemas.food import FoodCreate, FoodUpdate, FoodResponse, FoodSearchResult
from app.core.config import settings
from slowapi import Limiter
from slowapi.util import get_remote_address
from fastapi import Request

limiter = Limiter(key_func=get_remote_address)
router = APIRouter(prefix="/foods", tags=["Foods 🍽️"])


@router.post(
    "/",
    response_model=FoodResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add a new food item",
)
@limiter.limit(f"{settings.RATE_LIMIT_PER_MINUTE}/minute")
async def create_food(
    request: Request,
    data: FoodCreate,
    db: AsyncSession = Depends(get_db),
):
    """Add a new food item to the database."""
    service = FoodService(db)
    return await service.create_food(data)


@router.get(
    "/",
    response_model=dict,
    summary="List all foods with pagination",
)
@limiter.limit(f"{settings.RATE_LIMIT_PER_MINUTE}/minute")
async def list_foods(
    request: Request,
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(50, ge=1, le=500, description="Max records to return"),
    category: Optional[str] = Query(None, description="Filter by category"),
    db: AsyncSession = Depends(get_db),
):
    """List all food items with optional category filter."""
    service = FoodService(db)
    return await service.list_foods(skip=skip, limit=limit, category=category)


@router.get(
    "/search",
    response_model=list[FoodSearchResult],
    summary="Fuzzy search foods by name (Arabic or English)",
)
@limiter.limit(f"{settings.RATE_LIMIT_PER_MINUTE}/minute")
async def search_foods(
    request: Request,
    q: str = Query(..., min_length=2, description="Search query in Arabic or English"),
    threshold: float = Query(60.0, ge=0, le=100, description="Minimum match score"),
    limit: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
):
    """Fuzzy search foods. Works with Arabic names like 'فول مدمس' or English 'fava beans'."""
    service = FoodService(db)
    return await service.fuzzy_search(q, threshold=threshold, limit=limit)


@router.get(
    "/{food_id}",
    response_model=FoodResponse,
    summary="Get food by ID",
)
@limiter.limit(f"{settings.RATE_LIMIT_PER_MINUTE}/minute")
async def get_food(
    request: Request,
    food_id: int = Path(..., ge=1),
    db: AsyncSession = Depends(get_db),
):
    service = FoodService(db)
    return await service.get_food(food_id)


@router.patch(
    "/{food_id}",
    response_model=FoodResponse,
    summary="Update food item",
)
@limiter.limit(f"{settings.RATE_LIMIT_PER_MINUTE}/minute")
async def update_food(
    request: Request,
    food_id: int = Path(..., ge=1),
    data: FoodUpdate = ...,
    db: AsyncSession = Depends(get_db),
):
    service = FoodService(db)
    return await service.update_food(food_id, data)


@router.delete(
    "/{food_id}",
    summary="Delete food item",
    status_code=status.HTTP_200_OK,
)
@limiter.limit(f"{settings.RATE_LIMIT_PER_MINUTE}/minute")
async def delete_food(
    request: Request,
    food_id: int = Path(..., ge=1),
    db: AsyncSession = Depends(get_db),
):
    service = FoodService(db)
    return await service.delete_food(food_id)
