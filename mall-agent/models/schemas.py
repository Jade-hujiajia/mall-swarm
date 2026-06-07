from pydantic import BaseModel, Field
from typing import Optional


class ChatRequest(BaseModel):
    message: str = Field(..., description="用户输入的文本消息")
    user_id: str = Field(..., description="用户标识")
    conversation_id: Optional[str] = Field(None, description="会话ID，用于多轮对话")
    token: Optional[str] = Field(None, description="用户的 JWT token，用于转发请求")


class ProductItem(BaseModel):
    id: int
    name: str
    sub_title: Optional[str] = ""
    brand_name: Optional[str] = ""
    category_name: Optional[str] = ""
    price: Optional[float] = None
    stock: Optional[int] = None
    sales: Optional[int] = None
    pic: Optional[str] = ""


class ChatResponse(BaseModel):
    reply: str = Field(..., description="Agent 的文本回复")
    products: list[ProductItem] = Field(default_factory=list, description="推荐的商品列表")
    intent: Optional[str] = Field(None, description="识别的用户意图")
    conversation_id: Optional[str] = Field(None, description="会话ID")
    suggestions: list[str] = Field(default_factory=list, description="建议的追问或下一步操作")


class HealthResponse(BaseModel):
    status: str
    service: str
    version: str
