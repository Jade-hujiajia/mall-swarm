"""用户画像服务：对话摘要提取 + 持久化 + 偏好累积"""

import json
import os
import logging
from typing import Optional

logger = logging.getLogger(__name__)

PROFILES_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "profiles")


def _ensure_dir():
    os.makedirs(PROFILES_DIR, exist_ok=True)


def load_profile(user_id: str) -> dict:
    """加载用户画像"""
    _ensure_dir()
    path = os.path.join(PROFILES_DIR, f"{user_id}.json")
    try:
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception as e:
        logger.warning(f"Failed to load profile for {user_id}: {e}")
    return _empty_profile(user_id)


def save_profile(user_id: str, profile: dict):
    """保存用户画像"""
    _ensure_dir()
    path = os.path.join(PROFILES_DIR, f"{user_id}.json")
    try:
        profile["updated_at"] = _now()
        with open(path, "w", encoding="utf-8") as f:
            json.dump(profile, f, ensure_ascii=False, indent=2)
        logger.info(f"[profile] 已保存画像 {user_id}: interests={profile.get('interests',[])}")
    except Exception as e:
        logger.error(f"Failed to save profile for {user_id}: {e}")


def update_from_conversation(user_id: str, user_message: str, assistant_reply: str, products: list[dict]):
    """从一轮对话中提取用户偏好，累积到画像"""
    profile = load_profile(user_id)

    # 从本轮对话推断兴趣
    keywords = _extract_keywords(user_message, products)
    for kw in keywords:
        if kw not in profile["interests"]:
            profile["interests"].append(kw)

    # 累积品牌偏好
    brands = [p.get("brand_name") for p in products if p.get("brand_name")]
    for b in brands:
        profile["brand_preferences"][b] = profile["brand_preferences"].get(b, 0) + 1

    # 累积品类偏好
    categories = [p.get("category_name") for p in products if p.get("category_name")]
    for c in categories:
        profile["category_preferences"][c] = profile["category_preferences"].get(c, 0) + 1

    # 累积价格区间
    prices = [p.get("price") for p in products if p.get("price")]
    if prices:
        profile["price_range"]["min"] = min(profile["price_range"]["min"], min(prices)) if profile["price_range"]["min"] else min(prices)
        profile["price_range"]["max"] = max(profile["price_range"]["max"], max(prices)) if profile["price_range"]["max"] else max(prices)

    profile["total_conversations"] += 1
    profile["total_products_viewed"] += len(products)

    # 只保留 Top 10
    profile["interests"] = profile["interests"][-10:]
    profile["brand_preferences"] = dict(
        sorted(profile["brand_preferences"].items(), key=lambda x: x[1], reverse=True)[:10]
    )
    profile["category_preferences"] = dict(
        sorted(profile["category_preferences"].items(), key=lambda x: x[1], reverse=True)[:10]
    )

    save_profile(user_id, profile)
    return profile


def profile_to_prompt(profile: dict) -> str:
    """将画像转为可注入 prompt 的文本"""
    if profile["total_conversations"] == 0:
        return ""

    parts = []
    if profile["interests"]:
        parts.append(f"感兴趣的关键词: {', '.join(profile['interests'][-5:])}")
    if profile["category_preferences"]:
        top_cats = sorted(profile["category_preferences"].items(), key=lambda x: x[1], reverse=True)[:3]
        parts.append(f"常浏览品类: {', '.join(c[0] for c in top_cats)}")
    if profile["brand_preferences"]:
        top_brands = sorted(profile["brand_preferences"].items(), key=lambda x: x[1], reverse=True)[:3]
        parts.append(f"偏好品牌: {', '.join(b[0] for b in top_brands)}")
    if profile["price_range"]["max"]:
        parts.append(f"价格区间: ¥{profile['price_range']['min']}-¥{profile['price_range']['max']}")

    if not parts:
        return ""
    return "【用户画像】" + "；".join(parts) + f"（共{profile['total_conversations']}轮对话）"


def _empty_profile(user_id: str) -> dict:
    return {
        "user_id": user_id,
        "interests": [],
        "brand_preferences": {},
        "category_preferences": {},
        "price_range": {"min": None, "max": None},
        "total_conversations": 0,
        "total_products_viewed": 0,
        "created_at": _now(),
        "updated_at": _now(),
    }


def _extract_keywords(message: str, products: list[dict]) -> list[str]:
    """从用户消息和商品中提取关键词"""
    keywords = []
    # 从商品名提取品类词
    for p in products:
        cat = p.get("category_name", "")
        if cat and cat not in keywords:
            keywords.append(cat)
    return keywords


def _now() -> str:
    from datetime import datetime
    return datetime.now().isoformat()
