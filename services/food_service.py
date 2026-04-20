from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.food_repository import FoodRepository
from app.schemas.food import FoodCreate, FoodUpdate, FoodResponse, FoodSearchResult
from app.utils.fuzzy_search import fuzzy_search_foods
from loguru import logger
from fastapi import HTTPException, status


class FoodService:
    def __init__(self, db: AsyncSession):
        self.repo = FoodRepository(db)

    async def create_food(self, data: FoodCreate) -> FoodResponse:
        food = await self.repo.create(data)
        return FoodResponse.model_validate(food)

    async def get_food(self, food_id: int) -> FoodResponse:
        food = await self.repo.get_by_id(food_id)
        if not food:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Food id={food_id} not found")
        return FoodResponse.model_validate(food)

    async def list_foods(self, skip: int = 0, limit: int = 100, category: Optional[str] = None):
        foods = await self.repo.get_all(skip=skip, limit=limit, category=category)
        total = await self.repo.get_total_count(category=category)
        return {
            "items": [FoodResponse.model_validate(f) for f in foods],
            "total": total,
            "skip": skip,
            "limit": limit,
        }

    async def update_food(self, food_id: int, data: FoodUpdate) -> FoodResponse:
        food = await self.repo.update(food_id, data)
        if not food:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Food id={food_id} not found")
        return FoodResponse.model_validate(food)

    async def delete_food(self, food_id: int) -> dict:
        deleted = await self.repo.delete(food_id)
        if not deleted:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Food id={food_id} not found")
        return {"message": f"Food id={food_id} deleted successfully"}

    async def fuzzy_search(self, query: str, threshold: float = 60.0, limit: int = 10) -> List[FoodSearchResult]:
        all_foods = await self.repo.get_all_for_fuzzy()
        matches = fuzzy_search_foods(query, all_foods, threshold=threshold, limit=limit)

        results = []
        for food_id, name_en, name_ar, score in matches:
            food = await self.repo.get_by_id(food_id)
            if food:
                results.append(FoodSearchResult(
                    food=FoodResponse.model_validate(food),
                    score=round(score, 1),
                ))
        return results
