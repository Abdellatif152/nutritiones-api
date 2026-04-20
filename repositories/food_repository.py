from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete, func, or_
from sqlalchemy.exc import IntegrityError
from typing import List, Optional, Sequence
from app.models.food import Food
from app.schemas.food import FoodCreate, FoodUpdate
from loguru import logger


class FoodRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, data: FoodCreate) -> Food:
        food = Food(**data.model_dump())
        self.db.add(food)
        await self.db.flush()
        await self.db.refresh(food)
        logger.info(f"Created food: {food.name_en} (id={food.id})")
        return food

    async def get_by_id(self, food_id: int) -> Optional[Food]:
        result = await self.db.execute(select(Food).where(Food.id == food_id))
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 100, category: Optional[str] = None) -> Sequence[Food]:
        query = select(Food)
        if category:
            query = query.where(Food.category == category)
        query = query.offset(skip).limit(limit).order_by(Food.name_en)
        result = await self.db.execute(query)
        return result.scalars().all()

    async def get_total_count(self, category: Optional[str] = None) -> int:
        query = select(func.count()).select_from(Food)
        if category:
            query = query.where(Food.category == category)
        result = await self.db.execute(query)
        return result.scalar_one()

    async def update(self, food_id: int, data: FoodUpdate) -> Optional[Food]:
        food = await self.get_by_id(food_id)
        if not food:
            return None
        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(food, key, value)
        await self.db.flush()
        await self.db.refresh(food)
        return food

    async def delete(self, food_id: int) -> bool:
        food = await self.get_by_id(food_id)
        if not food:
            return False
        await self.db.delete(food)
        await self.db.flush()
        return True

    async def get_all_for_fuzzy(self) -> Sequence[Food]:
        """Get all foods for fuzzy matching (id, name_en, name_ar only)."""
        result = await self.db.execute(
            select(Food.id, Food.name_en, Food.name_ar, Food.category)
        )
        return result.all()

    async def search_by_name(self, query: str, limit: int = 10) -> Sequence[Food]:
        """Simple DB-level search before fuzzy."""
        pattern = f"%{query}%"
        result = await self.db.execute(
            select(Food)
            .where(or_(Food.name_en.ilike(pattern), Food.name_ar.ilike(pattern)))
            .limit(limit)
        )
        return result.scalars().all()

    async def bulk_create(self, items: List[FoodCreate]) -> int:
        count = 0
        for item in items:
            try:
                food = Food(**item.model_dump())
                self.db.add(food)
                count += 1
            except Exception as e:
                logger.warning(f"Skipping food {item.name_en}: {e}")
        await self.db.flush()
        return count
