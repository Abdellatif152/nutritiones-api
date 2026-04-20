"""
Core nutrition calculation service.
Combines LLM parsing + fuzzy matching + unit conversion.
"""
from typing import List, Optional, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from app.services.llm_parser import LLMParser
from app.repositories.food_repository import FoodRepository
from app.repositories.meal_log_repository import MealLogRepository
from app.utils.unit_converter import convert_to_grams
from app.utils.fuzzy_search import find_best_match
from app.schemas.nutrition import (
    ParsedFoodItem, NutritionTotals, MacroPercentages,
    NutritionCalculationResponse, DirectNutritionResponse,
)
from app.models.food import Food
from loguru import logger


class NutritionService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.food_repo = FoodRepository(db)
        self.meal_log_repo = MealLogRepository(db)
        self.llm_parser = LLMParser()

    async def calculate_from_text(
        self,
        text: str,
        save_log: bool = False,
        notes: Optional[str] = None,
    ) -> NutritionCalculationResponse:
        """Main entry point: parse text → match foods → calculate nutrition."""
        logger.info(f"Processing meal text ({len(text)} chars)")

        # 1. LLM parse
        llm_items = await self.llm_parser.parse_meal_text(text)

        # 2. Load all foods for fuzzy matching
        all_foods = await self.food_repo.get_all_for_fuzzy()

        parsed_items: List[ParsedFoodItem] = []
        warnings: List[str] = []
        unmatched: List[str] = []

        for item in llm_items:
            food_name = item.get("food_name", "")
            food_name_ar = item.get("food_name_ar", food_name)
            quantity = float(item.get("quantity", 1))
            unit = item.get("unit", "g")
            raw_text = item.get("raw_text", food_name)

            # Convert to grams
            grams = convert_to_grams(quantity, unit, food_name)

            # Fuzzy match: try English name first, then Arabic
            match = find_best_match(food_name, all_foods, threshold=55.0)
            if match is None:
                match = find_best_match(food_name_ar, all_foods, threshold=55.0)

            if match is None:
                warnings.append(f"Could not find '{food_name}' in database")
                unmatched.append(raw_text)
                parsed_items.append(ParsedFoodItem(
                    raw_text=raw_text,
                    food_name=food_name,
                    quantity=quantity,
                    unit=unit,
                    quantity_in_grams=grams,
                    matched_food_id=None,
                    matched_food_name_en=None,
                    matched_food_name_ar=None,
                    match_score=None,
                ))
                continue

            matched_id, matched_en, matched_ar, score = match
            food = await self.food_repo.get_by_id(matched_id)

            if food is None:
                unmatched.append(raw_text)
                continue

            # Calculate nutrition for this item
            factor = grams / 100.0
            parsed_items.append(ParsedFoodItem(
                raw_text=raw_text,
                food_name=food_name,
                quantity=quantity,
                unit=unit,
                quantity_in_grams=round(grams, 2),
                matched_food_id=food.id,
                matched_food_name_en=food.name_en,
                matched_food_name_ar=food.name_ar,
                match_score=round(score, 1),
                calories=round(food.calories_per_100g * factor, 2),
                protein_g=round(food.protein_g_per_100g * factor, 2),
                carbs_g=round(food.carbs_g_per_100g * factor, 2),
                fat_g=round(food.fat_g_per_100g * factor, 2),
                fiber_g=round((food.fiber_g_per_100g or 0) * factor, 2),
                sugar_g=round((food.sugar_g_per_100g or 0) * factor, 2),
                sodium_mg=round((food.sodium_mg_per_100g or 0) * factor, 2),
            ))

        # 3. Calculate totals
        totals = self._calculate_totals(parsed_items)

        # 4. Optionally save log
        meal_log_id = None
        if save_log:
            log = await self.meal_log_repo.create(
                raw_text=text,
                parsed_items=[item.model_dump() for item in parsed_items],
                totals=totals.model_dump(),
                notes=notes,
            )
            meal_log_id = log.id

        return NutritionCalculationResponse(
            original_text=text,
            parsed_items=parsed_items,
            totals=totals,
            meal_log_id=meal_log_id,
            warnings=warnings,
            unmatched_items=unmatched,
        )

    def _calculate_totals(self, items: List[ParsedFoodItem]) -> NutritionTotals:
        total_cal = sum(i.calories for i in items)
        total_prot = sum(i.protein_g for i in items)
        total_carb = sum(i.carbs_g for i in items)
        total_fat = sum(i.fat_g for i in items)
        total_fiber = sum(i.fiber_g for i in items)
        total_sugar = sum(i.sugar_g for i in items)
        total_sodium = sum(i.sodium_mg for i in items)

        # Macro percentages (by calories)
        prot_cal = total_prot * 4
        carb_cal = total_carb * 4
        fat_cal = total_fat * 9
        macro_total = prot_cal + carb_cal + fat_cal or 1

        return NutritionTotals(
            total_calories=round(total_cal, 2),
            total_protein_g=round(total_prot, 2),
            total_carbs_g=round(total_carb, 2),
            total_fat_g=round(total_fat, 2),
            total_fiber_g=round(total_fiber, 2),
            total_sugar_g=round(total_sugar, 2),
            total_sodium_mg=round(total_sodium, 2),
            macro_percentages=MacroPercentages(
                protein_pct=round(prot_cal / macro_total * 100, 1),
                carbs_pct=round(carb_cal / macro_total * 100, 1),
                fat_pct=round(fat_cal / macro_total * 100, 1),
            ),
        )

    async def calculate_direct(self, food_id: int, quantity_grams: float) -> Optional[DirectNutritionResponse]:
        food = await self.food_repo.get_by_id(food_id)
        if not food:
            return None

        factor = quantity_grams / 100.0
        macro_total = (food.protein_g_per_100g * 4 + food.carbs_g_per_100g * 4 + food.fat_g_per_100g * 9) * factor or 1

        nutrition = {
            "calories": round(food.calories_per_100g * factor, 2),
            "protein_g": round(food.protein_g_per_100g * factor, 2),
            "carbs_g": round(food.carbs_g_per_100g * factor, 2),
            "fat_g": round(food.fat_g_per_100g * factor, 2),
            "fiber_g": round((food.fiber_g_per_100g or 0) * factor, 2),
            "sugar_g": round((food.sugar_g_per_100g or 0) * factor, 2),
            "sodium_mg": round((food.sodium_mg_per_100g or 0) * factor, 2),
        }

        prot_cal = nutrition["protein_g"] * 4
        carb_cal = nutrition["carbs_g"] * 4
        fat_cal = nutrition["fat_g"] * 9
        mc = prot_cal + carb_cal + fat_cal or 1

        return DirectNutritionResponse(
            food={
                "id": food.id,
                "name_en": food.name_en,
                "name_ar": food.name_ar,
                "category": food.category,
                "source": food.source,
            },
            quantity_grams=quantity_grams,
            nutrition=nutrition,
            macro_percentages=MacroPercentages(
                protein_pct=round(prot_cal / mc * 100, 1),
                carbs_pct=round(carb_cal / mc * 100, 1),
                fat_pct=round(fat_cal / mc * 100, 1),
            ),
        )
