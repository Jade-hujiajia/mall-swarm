import logging
from config import DATA_SOURCE
from db import sample_data

logger = logging.getLogger(__name__)


async def search_products(
    keyword: str = "",
    brand_id: int | None = None,
    category_id: int | None = None,
    page_num: int = 1,
    page_size: int = 5,
    sort: int = 0,
    token: str = "",
) -> dict:
    """Search products. Tries MySQL first, falls back to built-in sample data."""

    # Try MySQL direct connection
    if DATA_SOURCE in ("auto", "mysql"):
        try:
            from db.mysql_client import search_products as mysql_search
            result = await mysql_search(
                keyword=keyword,
                brand_id=brand_id,
                category_id=category_id,
                page_num=page_num,
                page_size=page_size,
                sort=sort,
            )
            if result is not None:
                return result
        except Exception as e:
            logger.warning(f"MySQL search failed, using sample data: {e}")

    # Fallback to sample data
    if DATA_SOURCE in ("auto", "sample"):
        result = sample_data.search_products_in_memory(
            keyword=keyword,
            brand_id=brand_id,
            category_id=category_id,
            page_num=page_num,
            page_size=page_size,
            sort=sort,
        )
        return result

    return {"success": False, "error": "无可用数据源", "products": []}


async def search_simple(
    keyword: str, page_num: int = 1, page_size: int = 5, token: str = ""
) -> dict:
    """Simple keyword search."""
    return await search_products(keyword=keyword, page_num=page_num, page_size=page_size, sort=0, token=token)
