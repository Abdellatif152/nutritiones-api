from fastapi import APIRouter, Depends, Query, Path, Request
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.database import get_db
from app.repositories.meal_log_repository import MealLogRepository
from app.schemas.meal_log import MealLogResponse, MealLogListResponse
from app.core.config import settings
from slowapi import Limiter
from slowapi.util import get_remote_address
from fastapi import HTTPException

limiter = Limiter(key_func=get_remote_address)
router = APIRouter(prefix="/meal-logs", tags=["Meal Logs 📓"])


@router.get(
    "/",
    response_model=MealLogListResponse,
    summary="List all meal logs",
)
@limiter.limit(f"{settings.RATE_LIMIT_PER_MINUTE}/minute")
async def list_meal_logs(
    request: Request,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    repo = MealLogRepository(db)
    skip = (page - 1) * per_page
    logs = await repo.get_all(skip=skip, limit=per_page)
    total = await repo.get_total_count()
    return MealLogListResponse(
        items=[MealLogResponse.model_validate(log) for log in logs],
        total=total,
        page=page,
        per_page=per_page,
    )


@router.get(
    "/{log_id}",
    response_model=MealLogResponse,
    summary="Get meal log by ID",
)
@limiter.limit(f"{settings.RATE_LIMIT_PER_MINUTE}/minute")
async def get_meal_log(
    request: Request,
    log_id: int = Path(..., ge=1),
    db: AsyncSession = Depends(get_db),
):
    repo = MealLogRepository(db)
    log = await repo.get_by_id(log_id)
    if not log:
        raise HTTPException(status_code=404, detail=f"Meal log id={log_id} not found")
    return MealLogResponse.model_validate(log)
