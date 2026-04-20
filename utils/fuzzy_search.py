from rapidfuzz import fuzz, process
from typing import List, Tuple, Optional, Any
from loguru import logger


def fuzzy_search_foods(
    query: str,
    food_records: List[Any],
    threshold: float = 60.0,
    limit: int = 5,
) -> List[Tuple[int, str, str, float]]:
    """
    Fuzzy search across name_en and name_ar fields.
    Returns list of (food_id, name_en, name_ar, score).
    """
    if not food_records or not query:
        return []

    query_lower = query.lower().strip()
    candidates = []

    for record in food_records:
        food_id = record[0]
        name_en = record[1] or ""
        name_ar = record[2] or ""

        # Score against both names
        score_en = fuzz.WRatio(query_lower, name_en.lower())
        score_ar = fuzz.WRatio(query_lower, name_ar.lower())

        # Also try token sort for better Arabic handling
        score_en_token = fuzz.token_sort_ratio(query_lower, name_en.lower())
        score_ar_token = fuzz.token_sort_ratio(query_lower, name_ar.lower())

        best_score = max(score_en, score_ar, score_en_token, score_ar_token)

        if best_score >= threshold:
            candidates.append((food_id, name_en, name_ar, best_score))

    # Sort by score descending
    candidates.sort(key=lambda x: x[3], reverse=True)
    result = candidates[:limit]
    logger.debug(f"Fuzzy search '{query}' → {len(result)} matches (threshold={threshold})")
    return result


def find_best_match(
    query: str,
    food_records: List[Any],
    threshold: float = 55.0,
) -> Optional[Tuple[int, str, str, float]]:
    """Return the single best match or None."""
    results = fuzzy_search_foods(query, food_records, threshold=threshold, limit=1)
    return results[0] if results else None
