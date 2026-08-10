<template>
  <div class="container" style="padding-top: 24px;">
    <div style="display:flex;align-items:center;gap:12px;margin-bottom:20px">
      <h1 style="font-size:24px;margin:0">🤖 AI 智能导购</h1>
      <button @click="showDebug=!showDebug" :style="{padding:'4px 12px',fontSize:'12px',border:'1px solid #ccc',borderRadius:'6px',background:showDebug?'#ff4757':'#fff',color:showDebug?'#fff':'#666',cursor:'pointer'}">
        {{ showDebug ? '隐藏调试' : '🔍 调试' }}
      </button>
    </div>

    <!-- 对话区 -->
    <div class="chat-window" ref="chatWindow">
      <!-- 欢迎消息 -->
      <div v-if="messages.length === 0" class="welcome">
        <div class="welcome-icon">🤖</div>
        <h3>你好！我是你的 AI 购物助手</h3>
        <p>试试问我：</p>
        <div class="quick-asks">
          <button v-for="q in quickQuestions" :key="q" @click="send(q)" class="quick-btn">{{ q }}</button>
        </div>
      </div>

      <!-- 消息列表 -->
      <div v-for="(msg, i) in messages" :key="i" :class="['msg-row', msg.role]">
        <div class="msg-avatar">{{ msg.role === 'user' ? '👤' : '🤖' }}</div>
        <div class="msg-bubble">
          <div class="msg-text">{{ msg.content }}</div>

          <!-- 调试信息 -->
          <div v-if="msg.debug && showDebug" class="debug-info">
            🔍 <b>{{ msg.debug.intent }}</b> → {{ msg.debug.action }}
            ({{ msg.debug.keyword || '无关键词' }}, {{ msg.debug.productCount }}个商品, {{ msg.debug.latency }})
          </div>

          <!-- 商品卡片 -->
          <div v-if="msg.products?.length" class="product-list">
            <div v-for="p in msg.products" :key="p.id" class="agent-product-card" @click="goDetail(p.id)">
              <div class="apc-pic">📦</div>
              <div class="apc-info">
                <div class="apc-name">{{ p.name }}</div>
                <div class="apc-meta" v-if="p.brand_name">{{ p.brand_name }}</div>
                <div class="apc-price" v-if="p.price">¥{{ p.price }}</div>
              </div>
            </div>
          </div>

          <!-- 追问建议 -->
          <div v-if="msg.suggestions?.length" class="suggestions">
            <button v-for="s in msg.suggestions" :key="s" @click="send(s)" class="sug-btn">{{ s }}</button>
          </div>
        </div>
      </div>

      <!-- 加载中 -->
      <div v-if="loading" class="msg-row assistant">
        <div class="msg-avatar">🤖</div>
        <div class="msg-bubble typing">思考中<span class="dots">...</span></div>
      </div>
    </div>

    <!-- 输入区 -->
    <div class="chat-input-bar">
      <input
        v-model="input"
        placeholder="输入你想买的商品，如：推荐一款性价比高的手机"
        @keyup.enter="send()"
        :disabled="loading"
      />
      <button @click="send()" :disabled="loading || !input.trim()" class="btn-send">发送</button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, nextTick, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { chatWithAgent, type ChatResponse } from '../apis/agent'

const router = useRouter()
const chatWindow = ref<HTMLElement>()
const input = ref('')
const loading = ref(false)

const STORAGE_KEY = 'ai_chat_session'

interface Message {
  role: 'user' | 'assistant'
  content: string
  products?: any[]
  suggestions?: string[]
  debug?: { intent: string; action: string; keyword: string; productCount: number; latency: string }
}

// 从 sessionStorage 恢复会话（离开页面再返回不丢失）
function loadSession(): { messages: Message[], conversationId: string } {
  try {
    const raw = sessionStorage.getItem(STORAGE_KEY)
    if (raw) {
      const data = JSON.parse(raw)
      // 30分钟内有效
      if (data.timestamp && Date.now() - data.timestamp < 30 * 60 * 1000) {
        return { messages: data.messages || [], conversationId: data.conversationId || '' }
      }
    }
  } catch {}
  return { messages: [], conversationId: '' }
}

function saveSession(messages: Message[], conversationId: string) {
  try {
    sessionStorage.setItem(STORAGE_KEY, JSON.stringify({
      messages, conversationId, timestamp: Date.now()
    }))
  } catch {}
}

const saved = loadSession()
const messages = ref<Message[]>(saved.messages)
const conversationId = ref(saved.conversationId)
const showDebug = ref(false)

// 每次消息变化自动保存
watch([messages, conversationId], () => {
  saveSession(messages.value, conversationId.value)
}, { deep: true })

const quickQuestions = [
  '推荐一款性价比高的手机',
  '2000元以内的蓝牙耳机',
  '有什么适合送礼的商品',
  '最近有什么新品',
  '帮我找一款笔记本电脑'
]

async function send(question?: string) {
  const text = (question || input.value).trim()
  if (!text || loading.value) return

  input.value = ''
  messages.value.push({ role: 'user', content: text })
  loading.value = true

  await nextTick()
  scrollBottom()

  try {
    const t0 = Date.now()
    const res: ChatResponse = await chatWithAgent(text, conversationId.value)
    const latency = ((Date.now() - t0) / 1000).toFixed(1) + 's'
    conversationId.value = res.conversation_id

    messages.value.push({
      role: 'assistant',
      content: res.reply,
      products: res.products,
      suggestions: res.suggestions,
      debug: {
        intent: res.intent || '?',
        action: res.intent || '?',
        keyword: text,
        productCount: res.products?.length || 0,
        latency
      }
    })
  } catch {
    messages.value.push({ role: 'assistant', content: '抱歉，AI 服务暂时不可用，请稍后再试。' })
  } finally {
    loading.value = false
    await nextTick()
    scrollBottom()
  }
}

function scrollBottom() {
  if (chatWindow.value) {
    chatWindow.value.scrollTop = chatWindow.value.scrollHeight
  }
}

function goDetail(id: number) {
  router.push('/product/' + id)
}

onMounted(() => {
  if (messages.value.length > 0) {
    nextTick(() => scrollBottom())
  }
})
</script>

<style scoped>
.chat-window {
  background: #fff;
  border-radius: 12px;
  padding: 24px;
  min-height: 400px;
  max-height: 500px;
  overflow-y: auto;
  box-shadow: 0 1px 4px rgba(0,0,0,.06);
}

.welcome { text-align: center; padding: 40px 0; }
.welcome-icon { font-size: 64px; margin-bottom: 12px; }
.welcome h3 { font-size: 20px; margin-bottom: 8px; }
.welcome p { color: #888; margin-bottom: 16px; }

.quick-asks { display: flex; flex-wrap: wrap; gap: 8px; justify-content: center; }
.quick-btn {
  padding: 8px 16px;
  background: #f5f5f5;
  border: 1px solid #e8e8e8;
  border-radius: 20px;
  cursor: pointer;
  font-size: 13px;
  transition: all .2s;
}
.quick-btn:hover { background: #ff4757; color: #fff; border-color: #ff4757; }

.msg-row { display: flex; gap: 10px; margin-bottom: 20px; }
.msg-row.user { flex-direction: row-reverse; }
.msg-avatar { width: 36px; height: 36px; border-radius: 50%; background: #f0f0f0; display: flex; align-items: center; justify-content: center; font-size: 18px; flex-shrink: 0; }

.msg-bubble { max-width: 75%; }
.user .msg-bubble { text-align: right; }
.msg-text {
  display: inline-block;
  padding: 10px 16px;
  border-radius: 12px;
  font-size: 14px;
  line-height: 1.6;
}
.user .msg-text { background: #ff4757; color: #fff; border-bottom-right-radius: 4px; }
.assistant .msg-text { background: #f5f5f5; border-bottom-left-radius: 4px; }

.typing { color: #888; font-style: italic; padding: 10px 16px; background: #f5f5f5; border-radius: 12px; }

.debug-info {
  margin-top: 6px; padding: 6px 10px; background: #fffbe6; border: 1px solid #ffe58f;
  border-radius: 6px; font-size: 11px; color: #ad6800; line-height: 1.5;
}
.dots { animation: blink 1.5s infinite; }
@keyframes blink { 0%,100% { opacity: 0.2; } 50% { opacity: 1; } }

.product-list { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-top: 10px; }
.agent-product-card {
  display: flex; gap: 10px; background: #fff; border: 1px solid #f0f0f0;
  border-radius: 8px; padding: 10px; cursor: pointer; transition: all .2s;
}
.agent-product-card:hover { border-color: #ff4757; }
.apc-pic { width: 50px; height: 50px; background: #f5f5f5; border-radius: 6px; display: flex; align-items: center; justify-content: center; font-size: 24px; flex-shrink: 0; }
.apc-info { flex: 1; min-width: 0; }
.apc-name { font-size: 13px; font-weight: 500; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.apc-meta { font-size: 11px; color: #888; }
.apc-price { font-size: 15px; color: #ff4757; font-weight: 700; margin-top: 2px; }

.suggestions { margin-top: 8px; display: flex; flex-wrap: wrap; gap: 6px; }
.sug-btn {
  padding: 5px 12px; background: #fff; border: 1px solid #ff4757; color: #ff4757;
  border-radius: 16px; cursor: pointer; font-size: 12px; transition: all .2s;
}
.sug-btn:hover { background: #ff4757; color: #fff; }

.chat-input-bar {
  display: flex; gap: 10px; margin-top: 16px;
  background: #fff; padding: 12px 16px; border-radius: 12px; box-shadow: 0 1px 4px rgba(0,0,0,.06);
}
.chat-input-bar input {
  flex: 1; padding: 10px 16px; border: 1px solid #e8e8e8; border-radius: 24px;
  font-size: 14px; outline: none;
}
.chat-input-bar input:focus { border-color: #ff4757; }
.btn-send {
  padding: 10px 28px; background: #ff4757; color: #fff; border: none;
  border-radius: 24px; font-size: 14px; font-weight: 600; cursor: pointer;
}
.btn-send:disabled { opacity: 0.5; cursor: not-allowed; }
</style>