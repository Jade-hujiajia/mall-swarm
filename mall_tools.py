"""mall-ai 工具集：在 Agent 中直接调用网关 API，实现订单查询、用户信息等功能"""

import logging
import httpx
from config import GATEWAY_URL

logger = logging.getLogger(__name__)

# ===================== 订单工具 =====================

async def query_orders(user_id: str, status: int = -1, page_size: int = 5) -> dict:
    """查询用户订单列表"""
    try:
        params = {"status": status, "pageNum": 1, "pageSize": page_size}
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(
                f"{GATEWAY_URL}/mall-portal/order/list", params=params
            )
            if resp.status_code == 200:
                data = resp.json()
                if data.get("code") == 200:
                    orders = data.get("data", {}).get("list", [])
                    return {
                        "success": True,
                        "orders": [
                            {
                                "id": o.get("id"),
                                "orderSn": o.get("orderSn"),
                                "status": o.get("status"),
                                "totalAmount": o.get("totalAmount"),
                                "payAmount": o.get("payAmount"),
                                "createTime": o.get("createTime"),
                                "statusText": _order_status_text(o.get("status", 0)),
                            }
                            for o in orders
                        ],
                        "total": data.get("data", {}).get("total", 0),
                    }
    except Exception as e:
        logger.warning(f"订单查询失败: {e}")
    return {"success": False, "error": "订单查询服务不可用", "orders": []}


async def query_order_detail(order_id: int) -> dict:
    """查询单个订单详情"""
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(
                f"{GATEWAY_URL}/mall-portal/order/detail/{order_id}"
            )
            if resp.status_code == 200:
                data = resp.json()
                if data.get("code") == 200:
                    order = data.get("data", {})
                    items = order.get("orderItemList", [])
                    return {
                        "success": True,
                        "order": {
                            "id": order.get("id"),
                            "orderSn": order.get("orderSn"),
                            "status": _order_status_text(order.get("status", 0)),
                            "payAmount": order.get("payAmount"),
                            "createTime": order.get("createTime"),
                            "items": [
                                {
                                    "name": i.get("productName"),
                                    "price": i.get("productPrice"),
                                    "qty": i.get("productQuantity"),
                                }
                                for i in items
                            ],
                        },
                    }
    except Exception as e:
        logger.warning(f"订单详情查询失败: {e}")
    return {"success": False, "error": "订单详情查询失败"}


# ===================== 用户工具 =====================

async def query_user_profile(token: str = "") -> dict:
    """查询当前用户信息"""
    try:
        headers = {}
        if token:
            headers["Authorization"] = token
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(
                f"{GATEWAY_URL}/mall-portal/sso/info", headers=headers
            )
            if resp.status_code == 200:
                data = resp.json()
                if data.get("code") == 200:
                    user = data.get("data", {})
                    return {
                        "success": True,
                        "user": {
                            "id": user.get("id"),
                            "username": user.get("username"),
                            "nickname": user.get("nickname"),
                            "phone": user.get("phone"),
                            "integration": user.get("integration", 0),
                            "growth": user.get("growth", 0),
                        },
                    }
    except Exception as e:
        logger.warning(f"用户信息查询失败: {e}")
    return {"success": False, "error": "用户信息查询失败"}


# ===================== 快捷搜索 =====================

async def search_products_by_category(category: str, limit: int = 5) -> dict:
    """按品类搜索商品"""
    from tools.product_search import search_products
    return await search_products(keyword=category, page_size=limit)


async def search_products_by_brand(brand: str, limit: int = 5) -> dict:
    """按品牌搜索商品"""
    from tools.product_search import search_products
    return await search_products(keyword=brand, page_size=limit)


def _order_status_text(status: int) -> str:
    return {0: "待付款", 1: "待发货", 2: "已发货", 3: "已完成", 4: "已关闭"}.get(status, "未知")
