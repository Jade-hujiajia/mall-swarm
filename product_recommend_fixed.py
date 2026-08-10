import logging
import httpx
from config import GATEWAY_URL

logger = logging.getLogger(__name__)

GATEWAY_SEARCH_URL = f"{GATEWAY_URL}/mall-portal/product/search"


async def _gateway_search(keyword: str = "", page_size: int = 5, sort: int = 0) -> dict:
    """Search products via gateway API (real database)."""
    params = {"keyword": keyword, "pageNum": 1, "pageSize": page_size, "sort": sort}
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(GATEWAY_SEARCH_URL, params=params)
            if resp.status_code == 200:
                data = resp.json()
                if data.get("code") == 200:
                    page_data = data.get("data", {})
                    products = page_data.get("list", [])
                    return {
                        "success": True,
                        "products": [
                            {
                                "id": p.get("id"),
                                "name": p.get("name", ""),
                                "sub_title": p.get("subTitle", ""),
                                "brand_name": p.get("brandName", ""),
                                "category_name": p.get("productCategoryName", ""),
                                "price": p.get("price"),
                                "stock": p.get("stock"),
                                "sales": p.get("sale", 0),
                                "pic": p.get("pic", ""),
                            }
                            for p in products
                        ],
                        "total": page_data.get("total", 0),
                        "source": "gateway",
                    }
    except Exception as e:
        logger.warning(f"Gateway search error: {e}")
    return {"success": False, "error": "搜索服务不可用", "products": []}


async def recommend_by_product(
    product_id: int, page_num: int = 1, page_size: int = 5, token: str = ""
) -> dict:
    """Recommend similar products based on a known product ID."""
    return {"success": False, "error": "未找到相似商品", "products": []}


async def recommend_by_keyword(
    keyword: str, page_num: int = 1, page_size: int = 5, token: str = ""
) -> dict:
    """Recommend products based on keyword. Uses gateway API to search real database."""
    from tools.product_search import search_products

    # Use keyword search via gateway
    result = await search_products(keyword=keyword, page_num=page_num, page_size=page_size, sort=2, token=token)
    if result["success"] and result["total"] > 0:
        return result

    # Fallback: try empty search (latest/hot products)
    logger.info(f"No results for keyword '{keyword}', falling back to hot products")
    return await recommend_from_hot(page_num=page_num, page_size=page_size, token=token)


async def recommend_from_hot(
    page_num: int = 1, page_size: int = 5, token: str = ""
) -> dict:
    """Recommend hot-selling products from real database."""
    return await _gateway_search(keyword="", page_size=page_size, sort=2)
