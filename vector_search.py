"""向量检索引擎：字符 n-gram embedding + TF-IDF + 余弦相似度

零外部依赖，纯 Python 实现。适合电商短文本（商品名+品类+品牌）。
"""

import json
import math
import os
import logging
from collections import Counter
from typing import Optional

logger = logging.getLogger(__name__)

INDEX_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "product_vectors.json")


# ═══════════════════════════════════════════════════
# 向量化引擎
# ═══════════════════════════════════════════════════

def _tokenize(text: str) -> list[str]:
    """中文按单字+双字词组切分；英文按空格+小写"""
    tokens = []
    text = text.lower().strip()
    # 中文单字
    for ch in text:
        if '一' <= ch <= '鿿':
            tokens.append(ch)
    # 双字词组（中文）
    chars = [ch for ch in text if '一' <= ch <= '鿿']
    for i in range(len(chars) - 1):
        tokens.append(chars[i] + chars[i + 1])
    # 英文单词
    import re
    words = re.findall(r'[a-z0-9]+', text)
    for w in words:
        if len(w) >= 2:
            tokens.append(w)
    return tokens


def _build_tfidf(corpus: list[list[str]]) -> tuple[dict[str, int], list[dict[str, float]]]:
    """构建 TF-IDF 向量矩阵"""
    # 词表
    vocab: dict[str, int] = {}
    for tokens in corpus:
        for t in tokens:
            if t not in vocab:
                vocab[t] = len(vocab)

    # DF（文档频率）
    df = Counter()
    for tokens in corpus:
        for t in set(tokens):
            df[t] += 1

    N = len(corpus)
    # IDF
    idf = {t: math.log((N + 1) / (df[t] + 1)) + 1 for t in vocab}

    # TF-IDF 向量
    vectors = []
    for tokens in corpus:
        tf = Counter(tokens)
        vec = {}
        for t, f in tf.items():
            vec[t] = (f / len(tokens)) * idf.get(t, 0)
        vectors.append(vec)

    return vocab, vectors


def _cosine_similarity(vec_a: dict[str, float], vec_b: dict[str, float], vocab: dict[str, int]) -> float:
    """稀疏向量余弦相似度"""
    dot = 0.0
    norm_a = 0.0
    norm_b = 0.0

    for word in set(vec_a.keys()) | set(vec_b.keys()):
        a = vec_a.get(word, 0)
        b = vec_b.get(word, 0)
        dot += a * b
        norm_a += a * a
        norm_b += b * b

    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (math.sqrt(norm_a) * math.sqrt(norm_b))


# ═══════════════════════════════════════════════════
# 索引管理
# ═══════════════════════════════════════════════════

class ProductVectorIndex:
    def __init__(self):
        self.vocab: dict[str, int] = {}
        self.vectors: list[dict[str, float]] = []
        self.products: list[dict] = []

    def build(self, products: list[dict]):
        """从商品列表构建索引"""
        if not products:
            logger.warning("无商品数据，跳过索引构建")
            return

        self.products = products
        corpus = []
        for p in products:
            text = f"{p.get('name', '')} {p.get('category_name', '')} {p.get('brand_name', '')} {p.get('sub_title', '')}"
            corpus.append(_tokenize(text))

        self.vocab, self.vectors = _build_tfidf(corpus)
        logger.info(f"[vector_index] 构建完成: {len(self.vocab)}词表, {len(self.vectors)}个商品向量")

        # 持久化
        self._save()

    def search(self, query: str, top_k: int = 5) -> list[dict]:
        """语义搜索：返回 Top K 商品 + 相似度分数"""
        if not self.vectors:
            return []

        query_tokens = _tokenize(query)
        if not query_tokens:
            return []

        # 构建查询向量 (TF 部分)
        tf = Counter(query_tokens)
        query_vec = {}
        for t, f in tf.items():
            if t in self.vocab:
                query_vec[t] = f / len(query_tokens)

        if not query_vec:
            return []

        # 计算每个商品的相似度
        scored = []
        for i, vec in enumerate(self.vectors):
            sim = _cosine_similarity(query_vec, vec, self.vocab)
            scored.append((sim, self.products[i]))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [{"similarity": round(s, 4), **p} for s, p in scored[:top_k] if s > 0]

    def _save(self):
        """持久化向量索引"""
        try:
            os.makedirs(os.path.dirname(INDEX_PATH), exist_ok=True)
            with open(INDEX_PATH, "w", encoding="utf-8") as f:
                json.dump({
                    "vocab": self.vocab,
                    "products": self.products,
                }, f, ensure_ascii=False)
            logger.info(f"[vector_index] 已保存到 {INDEX_PATH}")
        except Exception as e:
            logger.warning(f"[vector_index] 保存失败: {e}")

    def load(self):
        """从文件加载索引"""
        if not os.path.exists(INDEX_PATH):
            logger.info("[vector_index] 索引文件不存在，需要构建")
            return False
        try:
            with open(INDEX_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.vocab = data.get("vocab", {})
            self.products = data.get("products", [])
            # 重新计算向量
            corpus = []
            for p in self.products:
                text = f"{p.get('name', '')} {p.get('category_name', '')} {p.get('brand_name', '')} {p.get('sub_title', '')}"
                corpus.append(_tokenize(text))
            _, self.vectors = _build_tfidf(corpus)
            logger.info(f"[vector_index] 已加载: {len(self.vectors)}个商品")
            return True
        except Exception as e:
            logger.warning(f"[vector_index] 加载失败: {e}")
            return False


# ═══════════════════════════════════════════════════
# 全局单例
# ═══════════════════════════════════════════════════

_index: Optional[ProductVectorIndex] = None


def get_index() -> ProductVectorIndex:
    global _index
    if _index is None:
        _index = ProductVectorIndex()
        if not _index.load():
            logger.info("[vector_index] 需要先 build_index() 构建")
    return _index


async def build_index_from_gateway():
    """从网关 API 获取所有商品，构建向量索引"""
    import httpx
    from config import GATEWAY_URL

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(
                f"{GATEWAY_URL}/mall-portal/product/search",
                params={"keyword": "", "pageNum": 1, "pageSize": 100}
            )
            if resp.status_code == 200:
                data = resp.json()
                if data.get("code") == 200:
                    raw = data.get("data", {}).get("list", [])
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
                        for p in raw
                    ]
                    idx = get_index()
                    idx.build(products)
                    logger.info(f"[vector_index] 从网关构建: {len(products)}个商品")
                    return True
    except Exception as e:
        logger.error(f"[vector_index] 网关构建失败: {e}")
    return False


async def vector_search(query: str, top_k: int = 5) -> list[dict]:
    """语义向量搜索"""
    idx = get_index()
    if not idx.vectors:
        await build_index_from_gateway()
    return idx.search(query, top_k)
