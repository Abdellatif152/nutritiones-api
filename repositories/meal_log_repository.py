from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional, Sequence
from app.models.meal_log import MealLog
from loguru import logger


class MealLogRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, raw_text: str, parsed_items: list, totals: dict, notes: Optional[str] = None) -> MealLog:
        log = MealLog(
            raw_text=raw_text,
            parsed_items=parsed_items,
            total_calories=totals.get("total_calories", 0),
            total_protein_g=totals.get("total_protein_g", 0),
            total_carbs_g=totals.get("total_carbs_g", 0),
            total_fat_g=totals.get("total_fat_g", 0),
            total_fiber_g=totals.get("total_fiber_g", 0),
            notes=notes,
        )
        self.db.add(log)
        await self.db.flush()
        await self.db.refresh(log)
        logger.info(f"Saved meal log id={log.id} calories={log.total_calories}")
        return log

    async def get_by_id(self, log_id: int) -> Optional[MealLog]:
        result = await self.db.execute(select(MealLog).where(MealLog.id == log_id))
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 20) -> Sequence[MealLog]:
        result = await self.db.execute(
            select(MealLog).offset(skip).limit(limit).order_by(MealLog.created_at.desc())
        )
        return result.scalars().all()

    async def get_total_count(self) -> int:
        result = await self.db.execute(select(func.count()).select_from(MealLog))
        return result.scalar_one()
