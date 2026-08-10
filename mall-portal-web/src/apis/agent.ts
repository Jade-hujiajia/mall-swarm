import axios from 'axios'

const AGENT_URL = 'http://localhost:8501/mall-agent'

export interface ProductItem {
  id: number
  name: string
  sub_title?: string
  brand_name?: string
  price?: number
  stock?: number
  sales?: number
  pic?: string
}

export interface ChatResponse {
  reply: string
  products: ProductItem[]
  intent?: string
  shopping_goal?: string
  conversation_id: string
  suggestions?: string[]
  engine?: string
}

export async function chatWithAgent(
  message: string,
  conversationId?: string
): Promise<ChatResponse> {
  const res = await axios.post(AGENT_URL + '/chat', {
    message,
    user_id: 'web-user',
    conversation_id: conversationId || undefined
  })
  return res.data
}

export async function getHealth() {
  const res = await axios.get(AGENT_URL + '/health')
  return res.data
}