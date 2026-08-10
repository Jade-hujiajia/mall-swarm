import json
import logging
from typing import Literal

from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

from agent.state import AgentState
from agent.prompts import SHOPPING_GUIDE_SYSTEM_PROMPT, RESPONSE_GENERATION_PROMPT
from tools.product_search import search_products, search_simple
from tools.product_recommend import recommend_by_keyword, recommend_from_hot
from tools.product_filter import get_filter_options, filter_products
from tools.user_context import get_user_history, get_user_collections, get_user_attentions
from config import LLM_API_KEY, LLM_BASE_URL, LLM_MODEL, LLM_TEMPERATURE, LLM_TIMEOUT

logger = logging.getLogger(__name__)


def build_llm() -> ChatOpenAI:
    return ChatOpenAI(
        model=LLM_MODEL,
        api_key=LLM_API_KEY,
        base_url=LLM_BASE_URL,
        temperature=LLM_TEMPERATURE,
        timeout=LLM_TIMEOUT,
    )


# ─── Node: Parse Intent ─────────────────────────────────────────────
async def parse_intent(state: AgentState) -> AgentState:
    """Analyze user input, classify intent and extract search parameters."""
    llm = build_llm()
    messages = state["messages"]
    user_input = messages[-1].content if messages else ""

    # 构建对话历史上下文（最多保留最近5轮）
    history_text = ""
    if len(messages) > 1:
        recent = messages[:-1][-10:]  # 最近5轮（一问一答=2条，取10条）
        history_parts = []
        for m in recent:
            role = "用户" if m.type == "human" else "助手"
            content = m.content[:200] if m.content else ""  # 截断长回复
            history_parts.append(f"{role}: {content}")
        if history_parts:
            history_text = "对话历史：\n" + "\n".join(history_parts) + "\n\n"

    prompt = f"""{SHOPPING_GUIDE_SYSTEM_PROMPT}

{history_text}用户输入："{user_input}"

请分析用户意图，输出 JSON（仅输出 JSON，不要其他内容）："""

    try:
        response = await llm.ainvoke([HumanMessage(content=prompt)])
        result = _parse_json_safe(response.content)
        state["intent"] = result.get("intent", "chat")
        state["action"] = result.get("action", "chat")
        state["search_params"] = result.get("search_params", {})
        state["needs_clarification"] = result.get("needs_clarification", False)
        logger.info(f"[parse_intent] 意图={state['intent']} 动作={state['action']} 参数={state['search_params']}")
    except Exception as e:
        logger.error(f"Intent parsing failed: {e}")
        state["intent"] = "chat"
        state["action"] = "chat"
        state["search_params"] = {}
        state["needs_clarification"] = False

    return state


# ─── Node: Route Action ─────────────────────────────────────────────
def route_action(state: AgentState) -> Literal[
    "call_search", "call_recommend", "call_filter",
    "call_user_context", "generate_response"
]:
    """Route to the appropriate tool node based on parsed intent."""
    action = state.get("action", "chat")
    routing = {
        "search_products": "call_search",
        "recommend_products": "call_recommend",
        "filter_products": "call_filter",
        "user_context": "call_user_context",
        "chat": "generate_response",
    }
    return routing.get(action, "generate_response")


# ─── Node: Call Search ──────────────────────────────────────────────
async def call_search(state: AgentState) -> AgentState:
    """Execute product search via mall-search service."""
    params = state.get("search_params", {})
    token = state.get("user_id", "")
    result = await search_products(
        keyword=params.get("keyword", ""),
        brand_id=params.get("brand_id"),
        category_id=params.get("category_id"),
        page_num=params.get("page_num", 1),
        page_size=params.get("page_size", 5),
        sort=params.get("sort", 0),
        token=token,
    )
    state["search_results"] = result.get("products", [])
    if not result.get("success"):
        state["error"] = result.get("error", "搜索失败")
    logger.info(f"[call_search] 找到 {len(state['search_results'])} 个商品, source={result.get('source')}")
    return state


# ─── Node: Call Recommend ───────────────────────────────────────────
async def call_recommend(state: AgentState) -> AgentState:
    """Recommend products based on user intent or hot items."""
    params = state.get("search_params", {})
    keyword = params.get("keyword", "")
    token = state.get("user_id", "")
    if keyword:
        result = await recommend_by_keyword(keyword=keyword, token=token)
    else:
        result = await recommend_from_hot(token=token)
    state["search_results"] = result.get("products", [])
    if not result.get("success"):
        state["error"] = result.get("error", "")
    logger.info(f"[call_recommend] 推荐 {len(state['search_results'])} 个商品, source={result.get('source')}")
    return state
async def call_filter(state: AgentState) -> AgentState:
    """Get filter options and apply filters to product search."""
    params = state.get("search_params", {})
    token = state.get("user_id", "")
    keyword = params.get("keyword", "")
    brand_id = params.get("brand_id")
    category_id = params.get("category_id")
    sort = params.get("sort", 0)

    if not keyword and not brand_id and not category_id:
        state["search_results"] = []
        state["error"] = "筛选需要指定关键词或品牌/分类"
        return state

    result = await filter_products(
        keyword=keyword,
        brand_id=brand_id,
        category_id=category_id,
        sort=sort,
        token=token,
    )
    state["search_results"] = result.get("products", [])
    return state


# ─── Node: Call User Context ────────────────────────────────────────
async def call_user_context(state: AgentState) -> AgentState:
    """Fetch user's browsing history, collections, and brand attentions."""
    user_id = state.get("user_id", "")
    token = state.get("user_id", "")
    contexts: dict = {}

    history = await get_user_history(user_id=user_id, token=token)
    if history.get("success"):
        contexts["history"] = history["history"]

    collections = await get_user_collections(user_id=user_id, token=token)
    if collections.get("success"):
        contexts["collections"] = collections["collections"]

    attentions = await get_user_attentions(user_id=user_id, token=token)
    if attentions.get("success"):
        contexts["attentions"] = attentions["attentions"]

    state["search_results"] = []  # user context goes into results for response generation
    if not contexts:
        state["error"] = "暂无浏览和收藏记录"
    else:
        state["search_results"] = [{"type": "user_context", "contexts": contexts}]
    return state


# ─── Node: Generate Response ────────────────────────────────────────
async def generate_response(state: AgentState) -> AgentState:
    """Synthesize tool results into a natural language shopping guide response."""
    llm = build_llm()
    messages = state["messages"]
    user_input = messages[-1].content if messages else ""
    intent = state.get("intent", "chat")
    results = state.get("search_results", [])
    error = state.get("error", "")

    # 构建对话历史上下文
    history_text = ""
    if len(messages) > 1:
        recent = messages[:-1][-6:]
        history_parts = []
        for m in recent:
            role = "用户" if m.type == "human" else "助手"
            content = m.content[:150] if m.content else ""
            history_parts.append(f"{role}: {content}")
        if history_parts:
            history_text = "对话历史：\n" + "\n".join(history_parts) + "\n\n"

    if error and not results:
        state["response"] = f"抱歉，{error}。请换个关键词试试，或者告诉我您的预算和偏好，我来帮您推荐。"
        return state

    # If user context was fetched, format it specially
    if results and isinstance(results[0], dict) and results[0].get("type") == "user_context":
        contexts = results[0].get("contexts", {})
        context_text = _format_user_context(contexts)
        prompt = f"""用户"{user_input}"，以下是该用户的历史行为数据：

{context_text}

请根据这些信息向用户推荐商品或帮用户理解自己的偏好。语气自然友好。"""
    elif results:
        products_text = json.dumps(results, ensure_ascii=False, indent=2)
        prompt = RESPONSE_GENERATION_PROMPT.format(
            user_input=f"{history_text}用户当前问题：{user_input}",
            intent_analysis=f"意图: {intent}",
            tool_results=f"搜索到 {len(results)} 个商品:\n{products_text}",
        )
    else:
        prompt = f"{history_text}用户当前说：\"{user_input}\"，没有搜到相关商品。请友好地告知用户，并关注对话历史中的上下文。"

    try:
        response = await llm.ainvoke([
            SystemMessage(content="你是专业的电商导购助手'小迈'，回复简洁自然。"),
            HumanMessage(content=prompt),
        ])
        state["response"] = response.content
        logger.info(f"[generate_response] 回复长度={len(response.content)}字, 已过滤到{len(state['search_results'])}个商品")
        # 只保留 LLM 回复中实际提到的商品，避免卡片比文字多
        if results and not (results[0].get("type") == "user_context" if isinstance(results[0], dict) else False):
            reply_text = response.content or ""
            mentioned = [
                r for r in results
                if (r.get("name") or "") in reply_text
            ]
            if mentioned:
                state["search_results"] = mentioned
    except Exception as e:
        logger.error(f"Response generation failed: {e}")
        if results:
            names = ", ".join([p.get("name", "商品") for p in results[:3]])
            state["response"] = f"为您找到以下商品：{names}。需要了解更多细节或进一步筛选吗？"
        else:
            state["response"] = "抱歉，我暂时遇到了问题。请稍后再试或换个方式描述您的需求。"

    return state


# ─── Node: Check Clarify ────────────────────────────────────────────
def check_clarify(state: AgentState) -> Literal["END", "generate_response"]:
    """Check if we need to ask clarifying questions. Always ends to prevent infinite loops."""
    results = state.get("search_results", [])
    needs = state.get("needs_clarification", False)

    if needs and not results and not state.get("_clarified"):
        state["_clarified"] = True
        state["response"] = state.get("response", "能再详细描述一下您的需求吗？比如：预算范围、品牌偏好、使用场景？")
        return "generate_response"

    return "END"


# ─── Build Graph ────────────────────────────────────────────────────
def build_graph() -> StateGraph:
    """Build and compile the LangGraph StateGraph for shopping guide Agent."""
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("parse_intent", parse_intent)
    workflow.add_node("call_search", call_search)
    workflow.add_node("call_recommend", call_recommend)
    workflow.add_node("call_filter", call_filter)
    workflow.add_node("call_user_context", call_user_context)
    workflow.add_node("generate_response", generate_response)

    # Edges
    workflow.set_entry_point("parse_intent")

    # Conditional routing from parse_intent to tool or response
    workflow.add_conditional_edges(
        "parse_intent",
        route_action,
        {
            "call_search": "call_search",
            "call_recommend": "call_recommend",
            "call_filter": "call_filter",
            "call_user_context": "call_user_context",
            "generate_response": "generate_response",
        },
    )

    # All tool nodes converge to generate_response
    workflow.add_edge("call_search", "generate_response")
    workflow.add_edge("call_recommend", "generate_response")
    workflow.add_edge("call_filter", "generate_response")
    workflow.add_edge("call_user_context", "generate_response")

    # After response, go directly to END (no clarify loop)
    workflow.add_edge("generate_response", END)

    memory = MemorySaver()
    app = workflow.compile(checkpointer=memory)
    return app


# ─── Helpers ────────────────────────────────────────────────────────
def _parse_json_safe(text: str) -> dict:
    """Extract JSON from LLM response (may be wrapped in markdown code blocks)."""
    text = text.strip()
    if text.startswith("```"):
        lines = text.split("\n")
        # Remove first line (```json) and last line (```)
        if lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines)

    # Try to find JSON object braces
    start = text.find("{")
    end = text.rfind("}") + 1
    if start != -1 and end > start:
        text = text[start:end]

    return json.loads(text)


def _format_user_context(contexts: dict) -> str:
    """Format user context data for the LLM prompt."""
    parts = []
    if contexts.get("history"):
        items = [f"{h.get('name', '商品')}(ID:{h.get('id')})" for h in contexts["history"][:5]]
        parts.append(f"最近浏览: {', '.join(items)}")
    if contexts.get("collections"):
        items = [f"{c.get('name', '商品')}(ID:{c.get('id')})" for c in contexts["collections"][:5]]
        parts.append(f"收藏商品: {', '.join(items)}")
    if contexts.get("attentions"):
        items = [a.get("brand_name", "品牌") for a in contexts["attentions"][:5]]
        parts.append(f"关注品牌: {', '.join(items)}")
    return "\n".join(parts) if parts else "暂无历史数据"
