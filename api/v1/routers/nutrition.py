from fastapi import APIRouter, Depends, status, Request
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.database import get_db
from app.services.nutrition_service import NutritionService
from app.schemas.nutrition import (
    NutritionCalculationRequest,
    NutritionCalculationResponse,
    DirectNutritionRequest,
    DirectNutritionResponse,
)
from app.core.config import settings
from slowapi import Limiter
from slowapi.util import get_remote_address
from fastapi import HTTPException

limiter = Limiter(key_func=get_remote_address)
router = APIRouter(prefix="/nutrition", tags=["Nutrition Calculator 🧮"])


@router.post(
    "/calculate",
    response_model=NutritionCalculationResponse,
    status_code=status.HTTP_200_OK,
    summary="Calculate nutrition from free text (Arabic/English)",
)
@limiter.limit("30/minute")
async def calculate_from_text(
    request: Request,
    body: NutritionCalculationRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Parse a free-text meal description in Arabic or English and calculate full nutrition info.

    **Example input:**
    ```
    100 جرام رز مصري، 2 بيضة مسلوقة، 150 جرام لحم مفروم، كوب لبن
    ```
    or:
    ```
    200g grilled chicken breast, 1 cup cooked rice, salad with olive oil
    ```
    """
    service = NutritionService(db)
    return await service.calculate_from_text(
        text=body.text,
        save_log=body.save_log,
        notes=body.notes,
    )


@router.post(
    "/calculate/direct",
    response_model=DirectNutritionResponse,
    summary="Calculate nutrition for a specific food by ID and weight",
)
@limiter.limit(f"{settings.RATE_LIMIT_PER_MINUTE}/minute")
async def calculate_direct(
    request: Request,
    body: DirectNutritionRequest,
    db: AsyncSession = Depends(get_db),
):
    """Calculate exact nutrition for a food item given its ID and weight in grams."""
    service = NutritionService(db)
    result = await service.calculate_direct(body.food_id, body.quantity_grams)
    if not result:
        raise HTTPException(status_code=404, detail=f"Food id={body.food_id} not found")
    return result
