"""
LLM-based free-text meal parser.
Supports Arabic and English using OpenAI or Grok API.
"""
import json
import re
from typing import List, Dict, Any, Optional
from openai import AsyncOpenAI
from app.core.config import settings
from loguru import logger

SYSTEM_PROMPT = """You are an expert nutritionist and food parser. Your job is to extract structured food items from free-text meal descriptions in Arabic OR English.

Rules:
1. Extract EVERY food item mentioned, no matter how it's written.
2. Normalize quantities to numbers (e.g., "نص" or "نص كيلو" = 0.5 kg, "ربع" = 0.25, "اتنين" or "٢" = 2).
3. Identify the unit correctly. Supported units: g, kg, piece, egg, cup, tbsp, tsp, ml, l, slice, plate, bowl, loaf, handful, can, رغيف, كوب, جرام, كيلو, بيضة, حبة, قطعة, طبق, ملعقة كبيرة, ملعقة صغيرة, شريحة.
4. If no unit is specified for a piece-type food (like eggs, fruits), use "piece".
5. If no unit is given for a bulk food (like rice, meat), assume grams and use 100g as default.
6. Standardize food names to their canonical English AND Arabic names.
7. Return ONLY a valid JSON array, no markdown, no explanation.

Output format (JSON array):
[
  {
    "raw_text": "original fragment from input",
    "food_name": "canonical English food name",
    "food_name_ar": "الاسم العربي الفصيح للأكل",
    "quantity": 2.0,
    "unit": "egg"
  }
]

Examples:
Input: "100 جرام رز مصري، 2 بيضة مسلوقة، 150 جرام لحم مفروم، كوب لبن"
Output:
[
  {"raw_text": "100 جرام رز مصري", "food_name": "white rice cooked", "food_name_ar": "رز أبيض مسلوق", "quantity": 100, "unit": "g"},
  {"raw_text": "2 بيضة مسلوقة", "food_name": "boiled egg", "food_name_ar": "بيضة مسلوقة", "quantity": 2, "unit": "egg"},
  {"raw_text": "150 جرام لحم مفروم", "food_name": "ground beef cooked", "food_name_ar": "لحم مفروم مطهي", "quantity": 150, "unit": "g"},
  {"raw_text": "كوب لبن", "food_name": "whole milk", "food_name_ar": "لبن كامل الدسم", "quantity": 1, "unit": "cup"}
]"""


class LLMParser:
    def __init__(self):
        self.client = AsyncOpenAI(
            api_key=settings.OPENAI_API_KEY,
            base_url=settings.OPENAI_BASE_URL,
        )

    async def parse_meal_text(self, text: str) -> List[Dict[str, Any]]:
        """Parse free-text meal description into structured items."""
        if not settings.OPENAI_API_KEY:
            logger.warning("No OPENAI_API_KEY set, using regex fallback parser")
            return self._fallback_parser(text)

        try:
            logger.info(f"Sending text to LLM for parsing: {text[:100]}...")
            response = await self.client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": f"Parse this meal:\n{text}"},
                ],
                temperature=0.1,
                max_tokens=2000,
                response_format={"type": "json_object"} if "gpt" in settings.OPENAI_MODEL else None,
            )

            content = response.choices[0].message.content.strip()
            logger.debug(f"LLM raw response: {content[:300]}")

            # Try to extract JSON array from response
            parsed = self._extract_json(content)
            logger.info(f"LLM parsed {len(parsed)} food items")
            return parsed

        except Exception as e:
            logger.error(f"LLM parsing failed: {e}, using fallback")
            return self._fallback_parser(text)

    def _extract_json(self, content: str) -> List[Dict[str, Any]]:
        """Extract JSON array from LLM response."""
        # Remove markdown code blocks if present
        content = re.sub(r'```json\s*', '', content)
        content = re.sub(r'```\s*', '', content)
        content = content.strip()

        # If it's a JSON object with an array inside
        if content.startswith('{'):
            obj = json.loads(content)
            # Look for array value
            for v in obj.values():
                if isinstance(v, list):
                    return v
            return []

        # Direct array
        if content.startswith('['):
            return json.loads(content)

        # Try to find array in content
        match = re.search(r'\[.*\]', content, re.DOTALL)
        if match:
            return json.loads(match.group())

        raise ValueError(f"Cannot extract JSON array from: {content[:200]}")

    def _fallback_parser(self, text: str) -> List[Dict[str, Any]]:
        """
        Simple regex-based fallback when LLM is not available.
        Handles basic patterns like "100g rice", "2 eggs", etc.
        """
        items = []
        # Split by common separators
        parts = re.split(r'[،,،\n]+', text)

        # Arabic numerals map
        arabic_to_english = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')

        patterns = [
            # "100 g/kg/جرام/كيلو food"
            r'(\d+(?:\.\d+)?)\s*(g|kg|جرام|جم|غرام|غم|كيلو|كيلوجرام|gram|grams|kilogram)\s+(.+)',
            # "N egg/piece/بيضة/حبة food"
            r'(\d+(?:\.\d+)?)\s*(egg|eggs|piece|pieces|بيضة|بيض|حبة|حبات)\s*(.+)?',
            # "N cup/كوب food"
            r'(\d+(?:\.\d+)?)\s*(cup|cups|كوب|أكواب)\s+(.+)',
            # "كوب food" (no number)
            r'(كوب|cup)\s+(.+)',
        ]

        for part in parts:
            part = part.strip().translate(arabic_to_english)
            if not part:
                continue

            matched = False
            for pattern in patterns:
                m = re.match(pattern, part, re.IGNORECASE)
                if m:
                    groups = m.groups()
                    if len(groups) == 3:
                        qty, unit, food = groups
                    elif len(groups) == 2:
                        qty, food = "1", groups[1]
                        unit = groups[0]
                    else:
                        continue

                    items.append({
                        "raw_text": part,
                        "food_name": (food or part).strip(),
                        "food_name_ar": (food or part).strip(),
                        "quantity": float(qty or 1),
                        "unit": unit.strip(),
                    })
                    matched = True
                    break

            if not matched and part:
                # Best-effort: treat as 1 serving
                items.append({
                    "raw_text": part,
                    "food_name": part,
                    "food_name_ar": part,
                    "quantity": 1.0,
                    "unit": "serving",
                })

        logger.info(f"Fallback parser extracted {len(items)} items")
        return items
