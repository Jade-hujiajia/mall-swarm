import logging
import httpx
from config import GATEWAY_URL

logger = logging.getLogger(__name__)

ES_URL = "http://elasticsearch:9200/pms/_search"
GATEWAY_SEARCH_URL = f"{GATEWAY_URL}/mall-portal/product/search"


async def search_via_es(
    keyword: str = "",
    brand_id: int | None = None,
    category_id: int | None = None,
    page_num: int = 1,
    page_size: int = 5,
    sort: int = 0,
) -> dict:
    """通过 Elasticsearch HTTP API 直接搜索商品（BM25 多字段匹配）"""
    from_ = (page_num - 1) * page_size

    # 构建 ES DSL
    must_clauses = []
    if keyword:
        must_clauses.append({"multi_match": {
            "query": keyword,
            "fields": ["name^10", "subTitle^5", "keywords^2", "brandName^3", "productCategoryName^3"]
        }})
    if brand_id:
        must_clauses.append({"term": {"brandId": brand_id}})
    if category_id:
        must_clauses.append({"term": {"productCategoryId": category_id}})

    query_body = {
        "query": {"bool": {"must": must_clauses}} if must_clauses else {"match_all": {}},
        "from": from_,
        "size": page_size,
    }

    sort_map = {1: {"id": "desc"}, 2: {"sale": "desc"}, 3: {"price": "asc"}, 4: {"price": "desc"}}
    if sort in sort_map:
        query_body["sort"] = [sort_map[sort], "_score"]

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.post(ES_URL, json=query_body)
            if resp.status_code == 200:
                data = resp.json()
                hits = data.get("hits", {}).get("hits", [])
                products = []
                for hit in hits:
                    src = hit.get("_source", {})
                    if "name" in src and src.get("name"):
                        products.append({
                            "id": src.get("id"),
                            "name": src.get("name", ""),
                            "sub_title": src.get("subTitle", ""),
                            "brand_name": src.get("brandName", ""),
                            "category_name": src.get("productCategoryName", ""),
                            "price": src.get("price"),
                            "stock": src.get("stock"),
                            "sales": src.get("sale", 0),
                            "pic": src.get("pic", ""),
                        })
                total = data.get("hits", {}).get("total", {}).get("value", 0)
                return {"success": True, "products": products, "total": total, "source": "elasticsearch"}
    except Exception as e:
        logger.warning(f"ES search failed: {e}")

    return {"success": False, "error": "ES搜索不可用", "products": []}


async def search_via_gateway(
    keyword: str = "",
    brand_id: int | None = None,
    category_id: int | None = None,
    page_num: int = 1,
    page_size: int = 5,
    sort: int = 0,
) -> dict:
    """Search products via gateway API (from real MySQL database)."""
    params = {
        "keyword": keyword,
        "pageNum": page_num,
        "pageSize": page_size,
        "sort": sort,
    }
    if brand_id:
        params["brandId"] = brand_id
    if category_id:
        params["productCategoryId"] = category_id

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(GATEWAY_SEARCH_URL, params=params)
            if resp.status_code == 200:
                data = resp.json()
                if data.get("code") == 200:
                    page_data = data.get("data", {})
                    raw_products = page_data.get("list", [])
                    # 映射字段
                    products = [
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
                        for p in raw_products
                    ]
                    # 关键词过滤：用拆词匹配代替全词匹配
                    # "宽松T恤" → 拆成 ["宽松","T恤"] → 匹配含"T恤"的商品
                    if keyword and products:
                        kw_parts = [keyword.lower()]
                        # 中文按空格/标点拆词；英文按空格拆
                        import re
                        parts = re.split(r'[\s,，、]+', keyword.lower())
                        if len(parts) > 1:
                            kw_parts = [p for p in parts if len(p) > 1]
                        products = [
                            p for p in products
                            if any(
                                part in (p.get("name") or "").lower()
                                or part in (p.get("category_name") or "").lower()
                                or part in (p.get("brand_name") or "").lower()
                                for part in kw_parts
                            )
                        ]
                    return {
                        "success": True,
                        "products": products,
                        "total": len(products),
                        "source": "gateway",
                    }
            logger.warning(f"Gateway search failed: HTTP {resp.status_code}")
    except Exception as e:
        logger.warning(f"Gateway search error: {e}")

    return {"success": False, "error": "搜索服务不可用", "products": []}


async def search_products(
    keyword: str = "",
    brand_id: int | None = None,
    category_id: int | None = None,
    page_num: int = 1,
    page_size: int = 5,
    sort: int = 0,
    token: str = "",
) -> dict:
    """Search products: ES BM25 优先，网关 MySQL 兜底"""
    # 优先 ES
    result = await search_via_es(
        keyword=keyword, brand_id=brand_id, category_id=category_id,
        page_num=page_num, page_size=page_size, sort=sort
    )
    if result["success"] and result["total"] > 0:
        return result

    # 兜底走网关 MySQL
    logger.info(f"ES returned 0 results for '{keyword}', falling back to MySQL")
    return await search_via_gateway(
        keyword=keyword, brand_id=brand_id, category_id=category_id,
        page_num=page_num, page_size=page_size, sort=sort
    )


async def search_simple(
    keyword: str, page_num: int = 1, page_size: int = 5, token: str = ""
) -> dict:
    """Simple keyword search."""
    return await search_products(keyword=keyword, page_num=page_num, page_size=page_size, sort=0, token=token)
