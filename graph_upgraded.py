import json
import asyncio
import logging
from typing import Literal

from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage

from agent.state import AgentState
from agent.prompts import SHOPPING_GUIDE_SYSTEM_PROMPT, RESPONSE_GENERATION_PROMPT, RANKING_PROMPT
from tools.product_search import search_products
from services.user_profile import load_profile, update_from_conversation, profile_to_prompt
from services.vector_search import vector_search, build_index_from_gateway
from tools.mall_tools import query_orders, query_order_detail, query_user_profile
from config import LLM_API_KEY, LLM_BASE_URL, LLM_MODEL, LLM_TEMPERATURE, LLM_TIMEOUT

logger = logging.getLogger(__name__)


def build_llm() -> ChatOpenAI:
    return ChatOpenAI(
        model=LLM_MODEL, api_key=LLM_API_KEY, base_url=LLM_BASE_URL,
        temperature=LLM_TEMPERATURE, timeout=LLM_TIMEOUT,
    )


# ═══════════════════════════════════════════════════════════════
# ① parse_intent — 意图解析 + 关键词扩展
# ═══════════════════════════════════════════════════════════════
async def parse_intent(state: AgentState) -> AgentState:
    llm = build_llm()
    messages = state["messages"]
    user_input = messages[-1].content if messages else ""

    history_text = ""
    if len(messages) > 1:
        recent = messages[:-1][-10:]
        parts = []
        for m in recent:
            role = "用户" if m.type == "human" else "助手"
            content = m.content[:200] if m.content else ""
            parts.append(f"{role}: {content}")
        if parts:
            history_text = "对话历史：\n" + "\n".join(parts) + "\n\n"

    # 加载用户画像
    user_id = state.get("user_id", "")
    profile_text = profile_to_prompt(load_profile(user_id)) if user_id else ""

    prompt = f"""{SHOPPING_GUIDE_SYSTEM_PROMPT}

{profile_text}
{history_text}用户输入："{user_input}"
"""

    try:
        response = await llm.ainvoke([HumanMessage(content=prompt)])
        result = _parse_json_safe(response.content)
        state["intent"] = result.get("intent", "chat")
        state["action"] = result.get("action", "chat")
        state["search_params"] = result.get("search_params", {})
        state["search_keywords"] = result.get("search_keywords", [user_input])
        state["needs_clarification"] = result.get("needs_clarification", False)

        # 兜底：如果没有扩展关键词，用原始输入
        if not state["search_keywords"]:
            state["search_keywords"] = [user_input]

        logger.info(
            f"[parse_intent] 意图={state['intent']} "
            f"关键词扩展={state['search_keywords']}"
        )
    except Exception as e:
        logger.error(f"Intent parsing failed: {e}")
        state["intent"] = "chat"
        state["action"] = "chat"
        state["search_keywords"] = [user_input]
        state["needs_clarification"] = False

    return state


# ═══════════════════════════════════════════════════════════════
# ② route_action — 路由分发
# ═══════════════════════════════════════════════════════════════
def route_action(state: AgentState) -> Literal[
    "call_multi_search", "call_search", "call_recommend", "generate_response"
]:
    action = state.get("action", "chat")
    # 多关键词时走多路召回
    keywords = state.get("search_keywords", [])
    if len(keywords) > 1 and action in ("search_products", "recommend_products"):
        return "call_multi_search"
    # 订单/用户走工具节点
    if action in ("query_orders", "query_user_info"):
        return "call_mall_tools"
    routing = {
        "search_products": "call_search",
        "recommend_products": "call_recommend",
        "filter_products": "call_search",
        "chat": "generate_response",
    }
    return routing.get(action, "generate_response")


# ═══════════════════════════════════════════════════════════════
# ③ call_multi_search — 多路并行召回
# ═══════════════════════════════════════════════════════════════
async def call_multi_search(state: AgentState) -> AgentState:
    keywords = state.get("search_keywords", [])
    token = state.get("user_id", "")

    # 并行搜索每个关键词（提取最后2-3个词作为核心搜索词）
    async def search_one(kw: str) -> list[dict]:
        # 取关键词中最后几个有意义的词（通常是品类词）
        parts = kw.replace('，',',').replace('、',',').split(',')
        simple_kw = parts[-1].strip() if len(parts) > 1 else kw.split()[-1] if ' ' in kw else kw
        result = await search_products(
            keyword=simple_kw, page_num=1, page_size=3, sort=2, token=token
        )
        return result.get("products", [])

    tasks = [search_one(kw) for kw in keywords[:5]]  # 最多5路
    all_results = await asyncio.gather(*tasks)

    # 去重（按 id）
    seen: set[int] = set()
    merged: list[dict] = []
    for products in all_results:
        for p in products:
            pid = p.get("id")
            if pid and pid not in seen:
                seen.add(pid)
                merged.append(p)

    state["all_search_results"] = merged
    logger.info(
        f"[call_multi_search] {len(keywords)}路召回 → 去重后 {len(merged)} 个候选"
    )
    return state


# ═══════════════════════════════════════════════════════════════
# ④ call_search — 单路搜索（兜底）
# ═══════════════════════════════════════════════════════════════
async def call_search(state: AgentState) -> AgentState:
    params = state.get("search_params", {})
    token = state.get("user_id", "")
    keyword = params.get("keyword", "")
    if not keyword:
        keywords = state.get("search_keywords", [])
        keyword = keywords[0] if keywords else ""
    result = await search_products(keyword=keyword, page_num=1, page_size=5, sort=0, token=token)
    state["all_search_results"] = result.get("products", [])
    state["search_results"] = result.get("products", [])
    logger.info(f"[call_search] '{keyword}' → {len(state['search_results'])} 个商品")
    return state


# ═══════════════════════════════════════════════════════════════
# ⑤ call_recommend — 推荐
# ═══════════════════════════════════════════════════════════════
async def call_recommend(state: AgentState) -> AgentState:
    from tools.product_recommend import recommend_by_keyword, recommend_from_hot
    params = state.get("search_params", {})
    keyword = params.get("keyword", "") or (state.get("search_keywords", [""])[0])
    token = state.get("user_id", "")
    if keyword:
        result = await recommend_by_keyword(keyword=keyword, token=token)
    else:
        result = await recommend_from_hot(token=token)
    state["all_search_results"] = result.get("products", [])
    state["search_results"] = result.get("products", [])
    logger.info(f"[call_recommend] '{keyword}' → {len(state['search_results'])} 个商品")
    return state


# ═══════════════════════════════════════════════════════════════
# ⑥ re_rank — LLM 重排
# ═══════════════════════════════════════════════════════════════
async def re_rank(state: AgentState) -> AgentState:
    candidates = state.get("all_search_results", [])
    if not candidates:
        state["search_results"] = []
        return state

    messages = state["messages"]
    user_input = messages[-1].content if messages else ""

    # 少于等于5个候选：用向量语义相似度重排
    if len(candidates) <= 5:
        messages = state["messages"]
        user_input = messages[-1].content if messages else ""
        try:
            vec_results = await vector_search(user_input, top_k=len(candidates))
            # 用向量搜索结果重排（保持已召回的商品，按语义相似度排序）
            id_to_score = {r["id"]: r.get("similarity", 0) for r in vec_results}
            state["search_results"] = sorted(
                candidates,
                key=lambda p: id_to_score.get(p["id"], 0),
                reverse=True
            )
            logger.info(f"[re_rank] 向量重排 {len(candidates)}个候选, top1={state['search_results'][0].get('name','?')[:20] if state['search_results'] else 'none'}")
        except Exception as e:
            logger.warning(f"[re_rank] 向量重排失败，降级为销量排序: {e}")
            state["search_results"] = sorted(
                candidates, key=lambda p: p.get("sales", 0), reverse=True
            )
        return state

    # LLM 重排
    top_n = min(5, len(candidates))
    products_text = json.dumps(
        [{"id": p["id"], "name": p.get("name", ""), "price": p.get("price"),
          "sales": p.get("sales", 0), "brand": p.get("brand_name", ""),
          "category": p.get("category_name", "")}
         for p in candidates],
        ensure_ascii=False, indent=2
    )

    prompt = RANKING_PROMPT.format(
        user_input=user_input,
        total=len(candidates),
        products_text=products_text,
        top_n=top_n,
    )

    try:
        llm = build_llm()
        response = await llm.ainvoke([HumanMessage(content=prompt)])
        ranked_ids = _parse_json_safe(response.content)
        if isinstance(ranked_ids, list):
            # 按 LLM 返回的ID顺序选出商品
            id_map = {p["id"]: p for p in candidates}
            ranked = [id_map[i] for i in ranked_ids if i in id_map]
            state["search_results"] = ranked[:top_n]
            logger.info(f"[re_rank] LLM 从{len(candidates)}个中选出{len(state['search_results'])}个")
            return state
    except Exception as e:
        logger.warning(f"[re_rank] LLM重排失败: {e}")

    # 兜底：按销量 + 价格匹配
    state["search_results"] = sorted(
        candidates, key=lambda p: p.get("sales", 0), reverse=True
    )[:top_n]
    logger.info(f"[re_rank] 兜底-销量排序, {len(state['search_results'])}个")
    return state


# ═══════════════════════════════════════════════════════════════
# ⑦ call_mall_tools — 订单查询 / 用户信息
# ═══════════════════════════════════════════════════════════════
async def call_mall_tools(state: AgentState) -> AgentState:
    """调 mall-ai 工具：查订单、查用户信息"""
    action = state.get("action", "")
    user_id = state.get("user_id", "")
    tool_result = {"success": False, "type": action, "data": {}}

    if action == "query_orders":
        result = await query_orders(user_id)
        if result["success"]:
            tool_result = {"success": True, "type": "orders", "orders": result["orders"], "total": result["total"]}
            logger.info(f"[call_mall_tools] 查到 {result['total']} 个订单")
        else:
            tool_result["error"] = result.get("error", "查询失败")

    elif action == "query_user_info":
        result = await query_user_profile()
        if result["success"]:
            tool_result = {"success": True, "type": "user_info", "user": result["user"]}
            logger.info(f"[call_mall_tools] 查到用户: {result['user'].get('username')}")
        else:
            tool_result["error"] = result.get("error", "查询失败")

    # 把工具结果放入 search_results（generate_response 从这读）
    state["search_results"] = [tool_result]
    return state


# ═══════════════════════════════════════════════════════════════
# ⑧ generate_response — LLM 生成回复
# ═══════════════════════════════════════════════════════════════
async def generate_response(state: AgentState) -> AgentState:
    llm = build_llm()
    messages = state["messages"]
    user_input = messages[-1].content if messages else ""
    intent = state.get("intent", "chat")
    results = state.get("search_results", [])
    error = state.get("error", "")

    history_text = ""
    if len(messages) > 1:
        recent = messages[:-1][-6:]
        parts = [f"{'用户' if m.type == 'human' else '助手'}: {m.content[:150]}" for m in recent]
        if parts:
            history_text = "对话历史：\n" + "\n".join(parts) + "\n\n"

    if error and not results:
        state["response"] = f"抱歉，{error}。请换个关键词试试，或者告诉我您的预算和偏好，我来帮您推荐。"
        return state

    # 处理工具结果（订单/用户信息）
    if results and isinstance(results[0], dict) and results[0].get("type") == "orders":
        orders = results[0].get("orders", [])
        total = results[0].get("total", 0)
        orders_text = json.dumps(orders, ensure_ascii=False, indent=2)
        prompt = f"""{history_text}用户当前问题："{user_input}"

用户查询了订单信息，以下是真实数据（共{total}个订单）：
{orders_text}

请用友好的语气回复用户，帮用户理解订单状态。"""
    elif results and isinstance(results[0], dict) and results[0].get("type") == "user_info":
        user = results[0].get("user", {})
        prompt = f"""{history_text}用户当前问题："{user_input}"

用户查询了个人信息，以下是真实数据：
{json.dumps(user, ensure_ascii=False)}

请用友好的语气回复用户。"""
    elif results and isinstance(results[0], dict) and results[0].get("type") == "orders":
        pass  # handled above
    elif results:
        products_text = json.dumps(results, ensure_ascii=False, indent=2)
        prompt = RESPONSE_GENERATION_PROMPT.format(
            user_input=f"{history_text}用户当前问题：{user_input}",
            intent_analysis=f"意图: {intent}",
            tool_results=f"精选 {len(results)} 个商品:\n{products_text}",
        )
    else:
        prompt = f"{history_text}用户说：\"{user_input}\"，没有搜到相关商品。请友好地告知并给出建议。"

    try:
        response = await llm.ainvoke([
            SystemMessage(content="你是专业的电商导购助手'小迈'，回复简洁自然。"),
            HumanMessage(content=prompt),
        ])
        state["response"] = response.content
        # 只保留LLM回复中提到的商品
        reply_text = response.content or ""
        mentioned = [r for r in results if (r.get("name") or "") in reply_text]
        if mentioned:
            state["search_results"] = mentioned
        logger.info(
            f"[generate_response] {len(response.content)}字, "
            f"保留{len(state['search_results'])}个商品卡片"
        )
    except Exception as e:
        logger.error(f"Response generation failed: {e}")
        if results:
            names = ", ".join([p.get("name", "商品") for p in results[:3]])
            state["response"] = f"为您找到以下商品：{names}。需要了解更多细节吗？"
        else:
            state["response"] = "抱歉，我暂时遇到了问题。请稍后再试。"

    return state


# ═══════════════════════════════════════════════════════════════
# ⑧ update_profile — 对话结束更新用户画像
# ═══════════════════════════════════════════════════════════════
async def update_profile(state: AgentState) -> AgentState:
    """从本轮对话中提取偏好，累积到用户画像"""
    try:
        user_id = state.get("user_id", "")
        if not user_id:
            return state

        messages = state["messages"]
        user_input = messages[-1].content if messages and messages[-1].type == "human" else ""
        assistant_reply = state.get("response", "")
        products = state.get("search_results", [])

        if user_input and products:
            update_from_conversation(user_id, user_input, assistant_reply, products)
            logger.info(f"[update_profile] 已更新画像: {user_id}, {len(products)}个商品")
        else:
            logger.debug(f"[update_profile] 跳过: input={bool(user_input)} products={len(products)}")
    except Exception as e:
        logger.warning(f"[update_profile] 画像更新失败: {e}")

    return state


# ═══════════════════════════════════════════════════════════════
# ⑨ Build Graph
# ═══════════════════════════════════════════════════════════════
def build_graph() -> StateGraph:
    workflow = StateGraph(AgentState)

    workflow.add_node("parse_intent", parse_intent)
    workflow.add_node("call_multi_search", call_multi_search)
    workflow.add_node("call_search", call_search)
    workflow.add_node("call_recommend", call_recommend)
    workflow.add_node("re_rank", re_rank)
    workflow.add_node("call_mall_tools", call_mall_tools)
    workflow.add_node("generate_response", generate_response)
    workflow.add_node("update_profile", update_profile)

    workflow.set_entry_point("parse_intent")

    workflow.add_conditional_edges(
        "parse_intent", route_action,
        {
            "call_multi_search": "call_multi_search",
            "call_search": "call_search",
            "call_recommend": "call_recommend",
            "call_mall_tools": "call_mall_tools",
            "generate_response": "generate_response",
        },
    )

    # 搜索/推荐/多路召回 → 重排 → 回复
    workflow.add_edge("call_multi_search", "re_rank")
    workflow.add_edge("call_search", "re_rank")
    workflow.add_edge("call_recommend", "re_rank")
    workflow.add_edge("re_rank", "generate_response")
    workflow.add_edge("call_mall_tools", "generate_response")
    workflow.add_edge("generate_response", "update_profile")
    workflow.add_edge("update_profile", END)

    memory = MemorySaver()
    return workflow.compile(checkpointer=memory)


# ═══════════════════════════════════════════════════════════════
# Helpers
# ═══════════════════════════════════════════════════════════════
def _parse_json_safe(text: str) -> dict | list:
    text = text.strip()
    if text.startswith("```"):
        lines = text.split("\n")
        if lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines)
    start = text.find("[") if text.strip().startswith("[") else text.find("{")
    end = (text.rfind("]") if text.strip().startswith("[") else text.rfind("}")) + 1
    if start != -1 and end > start:
        text = text[start:end]
    return json.loads(text)
