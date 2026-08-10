<template>
  <view class="chat-page">
    <!-- 对话区 -->
    <scroll-view class="chat-window" scroll-y :scroll-into-view="scrollTo" :scroll-with-animation="true">
      <!-- 欢迎 -->
      <view v-if="messages.length === 0" class="welcome">
        <text class="welcome-icon">🤖</text>
        <text class="welcome-title">AI 智能导购</text>
        <text class="welcome-desc">试试问我：</text>
        <view class="quick-list">
          <view v-for="q in quickQuestions" :key="q" class="quick-item" @tap="send(q)">
            {{ q }}
          </view>
        </view>
      </view>

      <!-- 消息 -->
      <view v-for="(msg, i) in messages" :key="i" :class="['msg-row', msg.role]">
        <view class="msg-avatar">{{ msg.role === 'user' ? '👤' : '🤖' }}</view>
        <view class="msg-bubble">
          <text class="msg-text">{{ msg.content }}</text>

          <!-- 商品卡片 -->
          <view v-if="msg.products?.length" class="product-list">
            <view v-for="p in msg.products" :key="p.id" class="p-card" @tap="goDetail(p.id)">
              <view class="p-pic">📦</view>
              <view class="p-info">
                <text class="p-name">{{ p.name }}</text>
                <text class="p-meta" v-if="p.brand_name">{{ p.brand_name }}</text>
                <text class="p-price" v-if="p.price">¥{{ p.price }}</text>
              </view>
            </view>
          </view>

          <!-- 追问 -->
          <view v-if="msg.suggestions?.length" class="sug-list">
            <text v-for="s in msg.suggestions" :key="s" class="sug-item" @tap="send(s)">{{ s }}</text>
          </view>
        </view>
      </view>

      <!-- 加载 -->
      <view v-if="loading" class="msg-row assistant">
        <view class="msg-avatar">🤖</view>
        <view class="msg-bubble">
          <text class="typing">思考中...</text>
        </view>
      </view>

      <view id="msg-bottom" style="height: 1px;"></view>
    </scroll-view>

    <!-- 输入 -->
    <view class="input-bar">
      <input
        v-model="input"
        class="input-box"
        placeholder="推荐一款性价比高的手机..."
        :disabled="loading"
        confirm-type="send"
        @confirm="send()"
      />
      <button class="send-btn" @tap="send()" :disabled="loading || !input.trim()">发送</button>
    </view>
  </view>
</template>

<script>
export default {
  data() {
    return {
      input: '',
      loading: false,
      conversationId: '',
      messages: [],
      scrollTo: '',
      quickQuestions: [
        '推荐一款性价比高的手机',
        '2000元以内的蓝牙耳机',
        '有什么适合送礼的商品',
        '最近有什么新品',
        '帮我找一款笔记本电脑'
      ]
    }
  },
  methods: {
    async send(question) {
      const text = (question || this.input).trim()
      if (!text || this.loading) return

      this.input = ''
      this.messages.push({ role: 'user', content: text })
      this.loading = true
      this.scrollToBottom()

      try {
        const [err, res] = await uni.request({
          url: 'http://localhost:8501/mall-agent/chat',
          method: 'POST',
          data: {
            message: text,
            conversation_id: this.conversationId || undefined
          }
        })

        if (res && res.statusCode === 200) {
          const data = res.data
          this.conversationId = data.conversation_id
          this.messages.push({
            role: 'assistant',
            content: data.reply,
            products: data.products || [],
            suggestions: data.suggestions || []
          })
        } else {
          this.messages.push({ role: 'assistant', content: 'AI 服务暂时不可用，请稍后再试' })
        }
      } catch {
        this.messages.push({ role: 'assistant', content: '网络异常，请稍后再试' })
      } finally {
        this.loading = false
        this.scrollToBottom()
      }
    },

    scrollToBottom() {
      this.$nextTick(() => {
        this.scrollTo = 'msg-bottom'
      })
    },

    goDetail(id) {
      uni.navigateTo({ url: '/pages/product/product?id=' + id })
    }
  }
}
</script>

<style scoped>
.chat-page {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: #f5f5f5;
}

.chat-window {
  flex: 1;
  padding: 16px;
  overflow-y: auto;
}

.welcome {
  text-align: center;
  padding: 60px 0;
}

.welcome-icon { font-size: 64px; }
.welcome-title { display: block; font-size: 20px; font-weight: 600; margin: 8px 0; }
.welcome-desc { display: block; color: #888; margin-bottom: 16px; font-size: 14px; }

.quick-list { display: flex; flex-wrap: wrap; gap: 8px; padding: 0 20px; justify-content: center; }

.quick-item {
  padding: 8px 14px;
  background: #fff;
  border: 1px solid #e8e8e8;
  border-radius: 20px;
  font-size: 13px;
}

.msg-row { display: flex; gap: 8px; margin-bottom: 16px; }
.msg-row.user { flex-direction: row-reverse; }

.msg-avatar {
  width: 32px; height: 32px;
  border-radius: 50%; background: #f0f0f0;
  display: flex; align-items: center; justify-content: center;
  font-size: 16px; flex-shrink: 0;
}

.msg-bubble { max-width: 75%; }
.msg-text {
  display: inline-block;
  padding: 8px 12px;
  border-radius: 10px;
  font-size: 14px;
  line-height: 1.5;
  word-break: break-all;
}
.user .msg-text { background: #fa436a; color: #fff; }
.assistant .msg-text { background: #fff; color: #333; }

.typing { color: #888; font-style: italic; padding: 8px 12px; background: #fff; border-radius: 10px; font-size: 13px; }

.product-list { margin-top: 8px; }
.p-card {
  display: flex; gap: 8px; background: #fafafa; border-radius: 6px;
  padding: 8px; margin-bottom: 6px;
}
.p-pic { width: 44px; height: 44px; background: #eee; border-radius: 4px; display: flex; align-items: center; justify-content: center; font-size: 20px; flex-shrink: 0; }
.p-info { flex: 1; min-width: 0; }
.p-name { font-size: 13px; font-weight: 500; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; display: block; }
.p-meta { font-size: 11px; color: #888; display: block; }
.p-price { font-size: 14px; color: #fa436a; font-weight: 700; }

.sug-list { margin-top: 6px; display: flex; flex-wrap: wrap; gap: 6px; }
.sug-item { padding: 4px 10px; background: #fff; border: 1px solid #fa436a; color: #fa436a; border-radius: 14px; font-size: 11px; }

.input-bar {
  display: flex; gap: 8px; padding: 10px 12px;
  background: #fff; border-top: 1px solid #eee;
}
.input-box {
  flex: 1; padding: 8px 12px; border: 1px solid #e8e8e8;
  border-radius: 20px; font-size: 14px; background: #f5f5f5;
  height: 36px;
}
.send-btn {
  padding: 0 20px; background: #fa436a; color: #fff;
  border: none; border-radius: 20px; font-size: 14px; line-height: 36px;
}
.send-btn[disabled] { opacity: 0.5; }
</style>
