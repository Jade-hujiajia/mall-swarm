import httpx
from config import MALL_PORTAL_URL, PORTAL_MEMBER_PATH, PORTAL_HOME_PATH, LLM_TIMEOUT


async def get_user_history(user_id: str, page_num: int = 1, page_size: int = 10, token: str = "") -> dict:
    """Get user's product browsing history from MongoDB via mall-portal."""
    url = f"{MALL_PORTAL_URL}{PORTAL_MEMBER_PATH}/readHistory/list"
    params = {"pageNum": page_num, "pageSize": page_size}
    headers = _build_headers(token, user_id)

    try:
        async with httpx.AsyncClient(timeout=LLM_TIMEOUT) as client:
            resp = await client.get(url, params=params, headers=headers)
            resp.raise_for_status()
            data = resp.json()
            if data.get("code") == 200:
                page_data = data.get("data", {})
                history = page_data.get("list", [])
                return {"success": True, "history": _format_history(history), "total": page_data.get("total", 0)}
            return {"success": False, "error": "获取浏览历史失败", "history": []}
    except Exception as e:
        return {"success": False, "error": str(e), "history": []}


async def get_user_collections(user_id: str, page_num: int = 1, page_size: int = 10, token: str = "") -> dict:
    """Get user's product collections from MongoDB via mall-portal."""
    url = f"{MALL_PORTAL_URL}{PORTAL_MEMBER_PATH}/productCollection/list"
    params = {"pageNum": page_num, "pageSize": page_size}
    headers = _build_headers(token, user_id)

    try:
        async with httpx.AsyncClient(timeout=LLM_TIMEOUT) as client:
            resp = await client.get(url, params=params, headers=headers)
            resp.raise_for_status()
            data = resp.json()
            if data.get("code") == 200:
                page_data = data.get("data", {})
                collections = page_data.get("list", [])
                return {"success": True, "collections": _format_collections(collections), "total": page_data.get("total", 0)}
            return {"success": False, "error": "获取收藏列表失败", "collections": []}
    except Exception as e:
        return {"success": False, "error": str(e), "collections": []}


async def get_user_attentions(user_id: str, page_num: int = 1, page_size: int = 10, token: str = "") -> dict:
    """Get user's brand attentions from MongoDB via mall-portal."""
    url = f"{MALL_PORTAL_URL}{PORTAL_MEMBER_PATH}/attention/list"
    params = {"pageNum": page_num, "pageSize": page_size}
    headers = _build_headers(token, user_id)

    try:
        async with httpx.AsyncClient(timeout=LLM_TIMEOUT) as client:
            resp = await client.get(url, params=params, headers=headers)
            resp.raise_for_status()
            data = resp.json()
            if data.get("code") == 200:
                page_data = data.get("data", {})
                attentions = page_data.get("list", [])
                return {"success": True, "attentions": _format_attentions(attentions), "total": page_data.get("total", 0)}
            return {"success": False, "error": "获取关注品牌失败", "attentions": []}
    except Exception as e:
        return {"success": False, "error": str(e), "attentions": []}


async def get_hot_products(page_num: int = 1, page_size: int = 5, token: str = "") -> dict:
    """Get homepage hot products from mall-portal."""
    url = f"{MALL_PORTAL_URL}{PORTAL_HOME_PATH}/hotProductList"
    params = {"pageNum": page_num, "pageSize": page_size}
    headers = {}
    if token:
        headers["Authorization"] = token if token.startswith("Bearer ") else f"Bearer {token}"

    try:
        async with httpx.AsyncClient(timeout=LLM_TIMEOUT) as client:
            resp = await client.get(url, params=params, headers=headers)
            resp.raise_for_status()
            data = resp.json()
            if data.get("code") == 200:
                products = data.get("data", [])
                return {"success": True, "hot_products": _format_products(products)}
            return {"success": False, "error": "获取热门商品失败"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def _build_headers(token: str, user_id: str) -> dict:
    headers = {"user": user_id}
    if token:
        headers["Authorization"] = token if token.startswith("Bearer ") else f"Bearer {token}"
    return headers


def _format_history(history: list[dict]) -> list[dict]:
    return [{
        "id": h.get("productId"),
        "name": h.get("productName", ""),
        "pic": h.get("productPic", ""),
        "price": h.get("productPrice"),
    } for h in history]


def _format_collections(collections: list[dict]) -> list[dict]:
    return [{
        "id": c.get("productId"),
        "name": c.get("productName", ""),
        "pic": c.get("productPic", ""),
        "price": c.get("productPrice"),
    } for c in collections]


def _format_attentions(attentions: list[dict]) -> list[dict]:
    return [{
        "brand_id": a.get("brandId"),
        "brand_name": a.get("brandName", ""),
        "brand_logo": a.get("brandLogo", ""),
    } for a in attentions]


def _format_products(products: list[dict]) -> list[dict]:
    formatted = []
    for p in products:
        formatted.append({
            "id": p.get("id"),
            "name": p.get("name", ""),
            "sub_title": p.get("subTitle", p.get("sub_title", "")),
            "brand_name": p.get("brandName", p.get("brand_name", "")),
            "price": p.get("price"),
            "sales": p.get("sale", p.get("sales", 0)),
            "pic": p.get("pic", ""),
        })
    return formatted
