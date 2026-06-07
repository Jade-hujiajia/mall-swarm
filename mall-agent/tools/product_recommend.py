import logging
from config import DATA_SOURCE
from db import sample_data

logger = logging.getLogger(__name__)


async def recommend_by_product(
    product_id: int, page_num: int = 1, page_size: int = 5, token: str = ""
) -> dict:
    """Recommend similar products based on a known product ID."""
    result = sample_data.recommend_by_product_id(product_id, page_size)
    if result.get("source"):
        result["source"] = "sample_data"
    return result


async def recommend_by_keyword(
    keyword: str, page_num: int = 1, page_size: int = 5, token: str = ""
) -> dict:
    """Recommend products based on keyword/scene. Uses search + scene matching."""
    from tools.product_search import search_products

    # First try keyword search
    result = await search_products(keyword=keyword, page_num=page_num, page_size=page_size, sort=2, token=token)
    if result["success"] and result["total"] > 0:
        result["source"] = result.get("source", "keyword_search")
        return result

    # If no results, try scene-based recommendation
    return sample_data.recommend_by_scene(keyword, page_size)


async def recommend_from_hot(
    page_num: int = 1, page_size: int = 5, token: str = ""
) -> dict:
    """Recommend hot-selling products."""
    return sample_data.get_hot_products(page_size)
