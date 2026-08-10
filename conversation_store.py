"""对话持久化：JSON 文件存储，重启不丢"""

import json
import os
import logging
from langchain_core.messages import HumanMessage, AIMessage

logger = logging.getLogger(__name__)

STORE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "conversations")


def _ensure_dir():
    os.makedirs(STORE_DIR, exist_ok=True)


def save(conversation_id: str, messages: list, response: str, intent: str, products: list):
    """保存一轮对话到文件"""
    _ensure_dir()
    path = os.path.join(STORE_DIR, f"{conversation_id}.json")
    try:
        # 加载已有记录，追加新消息
        data = {"messages": [], "intent": intent, "products": []}
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)

        # 追加用户消息（如果不在已有记录中）
        for msg in messages:
            if isinstance(msg, HumanMessage):
                data["messages"].append({"role": "human", "content": msg.content})
            elif isinstance(msg, AIMessage):
                data["messages"].append({"role": "ai", "content": msg.content})

        # 追加 AI 回复
        if response and (not data["messages"] or data["messages"][-1].get("role") != "ai" or data["messages"][-1].get("content") != response):
            data["messages"].append({"role": "ai", "content": response})

        data["intent"] = intent
        data["products"] = [{"id": p.get("id"), "name": p.get("name", ""), "price": p.get("price")} for p in products]

        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        logger.info(f"[conversation] 已保存 {conversation_id}: {len(data['messages'])}条消息")
    except Exception as e:
        logger.error(f"[conversation] 保存失败 {conversation_id}: {e}")


def load(conversation_id: str) -> list:
    """从文件加载历史消息，返回 LangChain Message 列表"""
    _ensure_dir()
    path = os.path.join(STORE_DIR, f"{conversation_id}.json")
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        messages = []
        for m in data.get("messages", []):
            if m["role"] == "human":
                messages.append(HumanMessage(content=m["content"]))
            elif m["role"] == "ai":
                messages.append(AIMessage(content=m["content"]))
        logger.info(f"[conversation] 已恢复 {conversation_id}: {len(messages)}条消息")
        return messages
    except Exception as e:
        logger.warning(f"[conversation] 加载失败 {conversation_id}: {e}")
        return []
