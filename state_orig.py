from typing import TypedDict, Annotated, Sequence, Optional, Any
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage


class SearchParams(TypedDict, total=False):
    keyword: str
    brand_id: Optional[int]
    category_id: Optional[int]
    page_num: int
    page_size: int
    sort: int  # 0=相关度, 1=最新, 2=销量, 3=价格升序, 4=价格降序


class ProductInfo(TypedDict, total=False):
    id: int
    name: str
    sub_title: str
    keywords: str
    brand_name: str
    category_name: str
    price: float
    stock: int
    sales: int
    pic: str


class AgentState(TypedDict, total=False):
    messages: Annotated[Sequence[BaseMessage], add_messages]
    user_id: str
    intent: str
    action: str
    search_params: dict
    search_results: list[dict]
    response: str
    needs_clarification: bool
    error: str
    _clarified: bool
