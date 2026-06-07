import logging
from typing import Optional
import aiomysql
from config import MYSQL_HOST, MYSQL_PORT, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DATABASE

logger = logging.getLogger(__name__)

_pool: Optional[aiomysql.Pool] = None


async def get_pool() -> aiomysql.Pool:
    global _pool
    if _pool is None:
        try:
            _pool = await aiomysql.create_pool(
                host=MYSQL_HOST,
                port=MYSQL_PORT,
                user=MYSQL_USER,
                password=MYSQL_PASSWORD,
                db=MYSQL_DATABASE,
                charset="utf8mb4",
                minsize=1,
                maxsize=5,
                connect_timeout=3,
            )
            logger.info(f"MySQL pool created: {MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DATABASE}")
        except Exception as e:
            logger.warning(f"MySQL connection failed: {e}")
            _pool = None
            raise
    return _pool


async def check_connection() -> bool:
    try:
        pool = await get_pool()
        async with pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute("SELECT 1")
            return True
    except Exception:
        return False


async def search_products(
    keyword: str = "",
    brand_id: int | None = None,
    category_id: int | None = None,
    page_num: int = 1,
    page_size: int = 5,
    sort: int = 0,
) -> dict:
    """Search products in MySQL pms_product table with LIKE matching."""
    try:
        pool = await get_pool()
    except Exception:
        return None  # signal to use fallback

    try:
        async with pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                conditions = ["delete_status = 0", "publish_status = 1"]
                params = []

                if keyword:
                    kw = f"%{keyword}%"
                    conditions.append("(name LIKE %s OR sub_title LIKE %s OR keywords LIKE %s OR brand_name LIKE %s OR product_category_name LIKE %s)")
                    params.extend([kw, kw, kw, kw, kw])

                if brand_id is not None:
                    conditions.append("brand_id = %s")
                    params.append(brand_id)

                if category_id is not None:
                    conditions.append("product_category_id = %s")
                    params.append(category_id)

                where = " AND ".join(conditions)

                order_map = {
                    0: "CASE WHEN name LIKE %s THEN 0 ELSE 1 END",
                    1: "id DESC",
                    2: "sale DESC",
                    3: "price ASC",
                    4: "price DESC",
                }
                order_by = order_map.get(sort, "sale DESC")
                if sort == 0 and keyword:
                    kw_param = f"%{keyword}%"
                    order_by = f"CASE WHEN name LIKE '{kw_param}' THEN 0 ELSE 1 END"
                else:
                    order_by = order_map.get(sort, "sale DESC")

                # Count
                count_sql = f"SELECT COUNT(*) as total FROM pms_product WHERE {where}"
                await cur.execute(count_sql, params)
                total_row = await cur.fetchone()
                total = total_row["total"] if total_row else 0

                # Query
                offset = (page_num - 1) * page_size
                query_sql = f"""
                    SELECT id, name, sub_title, keywords, brand_name, product_category_name,
                           price, original_price, promotion_price, stock, sale, pic
                    FROM pms_product
                    WHERE {where}
                    ORDER BY {order_by}
                    LIMIT %s OFFSET %s
                """
                await cur.execute(query_sql, params + [page_size, offset])
                rows = await cur.fetchall()

                products = []
                for row in rows:
                    products.append({
                        "id": row["id"],
                        "name": row["name"] or "",
                        "sub_title": row["sub_title"] or "",
                        "keywords": row["keywords"] or "",
                        "brand_name": row["brand_name"] or "",
                        "category_name": row["product_category_name"] or "",
                        "price": float(row["price"]) if row["price"] else 0,
                        "original_price": float(row["original_price"]) if row["original_price"] else None,
                        "promotion_price": float(row["promotion_price"]) if row["promotion_price"] else None,
                        "stock": row["stock"] or 0,
                        "sales": row["sale"] or 0,
                        "pic": row["pic"] or "",
                    })

                return {
                    "success": True,
                    "total": total,
                    "products": products,
                    "source": "mysql",
                }
    except Exception as e:
        logger.error(f"MySQL search failed: {e}")
        return None  # signal to use fallback


async def close_pool():
    global _pool
    if _pool:
        _pool.close()
        await _pool.wait_closed()
        _pool = None
        logger.info("MySQL pool closed")
