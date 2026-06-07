import httpx
from config import MALL_SEARCH_URL, SEARCH_PATH, LLM_TIMEOUT


async def get_filter_options(keyword: str, token: str = "") -> dict:
    """Get aggregation/filter options (brands, categories, attributes) for a keyword."""
    url = f"{MALL_SEARCH_URL}{SEARCH_PATH}/search/relate"
    params = {"keyword": keyword}
    headers = {}
    if token:
        headers["Authorization"] = token if token.startswith("Bearer ") else f"Bearer {token}"

    try:
        async with httpx.AsyncClient(timeout=LLM_TIMEOUT) as client:
            resp = await client.get(url, params=params, headers=headers)
            resp.raise_for_status()
            data = resp.json()
            if data.get("code") == 200:
                related = data.get("data", {})
                return {
                    "success": True,
                    "brands": related.get("brandList", related.get("brands", [])),
                    "categories": related.get("productCategoryList", related.get("categories", [])),
                    "attributes": related.get("productAttrList", related.get("attributes", [])),
                }
            return {"success": False, "error": data.get("message", "获取筛选信息失败")}
    except Exception as e:
        return {"success": False, "error": str(e)}


async def filter_products(
    keyword: str = "",
    brand_id: int | None = None,
    category_id: int | None = None,
    page_num: int = 1,
    page_size: int = 5,
    sort: int = 0,
    token: str = "",
) -> dict:
    """Apply filters to product search. Delegates to product_search with filter params."""
    from tools.product_search import search_products
    return await search_products(
        keyword=keyword,
        brand_id=brand_id,
        category_id=category_id,
        page_num=page_num,
        page_size=page_size,
        sort=sort,
        token=token,
    )
