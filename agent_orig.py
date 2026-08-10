import uuid
import logging
from fastapi import APIRouter, HTTPException
from langchain_core.messages import HumanMessage, AIMessage

from models.schemas import ChatRequest, ChatResponse, ProductItem, HealthResponse
from agent.graph import build_graph
from agent.state import AgentState
from services.conversation_store import save as save_conversation, load as load_conversation

logger = logging.getLogger(__name__)

router = APIRouter()

_graph = build_graph()


@router.get("/health")
async def health():
    return HealthResponse(status="UP", service="mall-agent", version="1.0.0")


@router.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    """Main chat endpoint for the intelligent shopping guide agent."""
    conversation_id = req.conversation_id or str(uuid.uuid4())

    try:
        # 从文件恢复历史消息（重启不丢）
        history_messages = load_conversation(conversation_id)
        history_messages.append(HumanMessage(content=req.message))

        initial_state: AgentState = {
            "messages": history_messages,
            "user_id": req.user_id,
            "intent": "",
            "action": "",
            "search_params": {},
            "search_results": [],
            "response": "",
            "needs_clarification": False,
            "error": "",
        }

        config = {"configurable": {"thread_id": conversation_id}, "recursion_limit": 50}
        result = await _graph.ainvoke(initial_state, config)

        products = _extract_products(result.get("search_results", []))
        reply = result.get("response", "抱歉，我暂时无法处理您的请求。")

        # 持久化本轮对话到文件
        save_conversation(conversation_id, history_messages, reply,
                          result.get("intent", ""), result.get("search_results", []))

        return ChatResponse(
            reply=reply,
            products=products,
            intent=result.get("intent"),
            conversation_id=conversation_id,
            suggestions=_generate_suggestions(result),
        )

    except Exception as e:
        logger.exception(f"Agent chat error: {e}")
        raise HTTPException(status_code=500, detail=f"Agent 服务异常: {str(e)}")


@router.get("/conversation/{conversation_id}/history")
async def get_history(conversation_id: str):
    """Retrieve conversation history from LangGraph checkpoint."""
    try:
        config = {"configurable": {"thread_id": conversation_id}}
        state = await _graph.aget_state(config)
        if state and state.values:
            messages = state.values.get("messages", [])
            return {
                "conversation_id": conversation_id,
                "messages": [
                    {"role": m.type, "content": m.content}
                    for m in messages
                ],
            }
        return {"conversation_id": conversation_id, "messages": []}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


def _extract_products(results: list[dict]) -> list[ProductItem]:
    products = []
    for item in results:
        if item.get("type") == "user_context":
            continue
        try:
            products.append(ProductItem(
                id=item.get("id", 0),
                name=item.get("name", ""),
                sub_title=item.get("sub_title", ""),
                brand_name=item.get("brand_name", ""),
                category_name=item.get("category_name", ""),
                price=item.get("price"),
                stock=item.get("stock"),
                sales=item.get("sales", 0),
                pic=item.get("pic", ""),
            ))
        except Exception:
            continue
    return products


def _generate_suggestions(result: dict) -> list[str]:
    intent = result.get("intent", "")
    suggestions = {
        "search": ["按价格排序看看", "只看这个品牌", "有更便宜的选择吗？"],
        "recommend": ["再推荐几个类似的", "有什么新品吗？", "有优惠活动吗？"],
        "filter": ["按销量排序", "缩小价格范围", "看看其他品牌"],
        "user_context": ["帮我推荐类似的", "最近有什么新品？", "查看热门商品"],
        "chat": ["我想买手机", "推荐个礼物", "看看热销商品"],
    }
    return suggestions.get(intent, ["搜索商品", "查看推荐", "筛选结果"])
