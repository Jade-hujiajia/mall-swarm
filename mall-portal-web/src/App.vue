<template>
  <div>
    <header class="header">
      <div class="header-inner">
        <a href="/" class="header-logo">🛒 Mall<span>商城</span></a>
        <div class="header-search">
          <input v-model="keyword" @keyup.enter="goSearch" placeholder="搜索商品..." />
          <button @click="goSearch">搜索</button>
        </div>
        <nav class="header-nav">
          <a href="/ai">🤖 AI 导购</a>
          <a href="/cart">🛍️ 购物车<span v-if="cartCount" class="cart-badge">{{ cartCount }}</span></a>
          <template v-if="userStore.isLoggedIn">
o            <a href="/profile">👤 个人信息</a>
            <a href="/orders">📋 我的订单</a>
            <a href="#" @click.prevent="userStore.logout()">退出</a>
          </template>
          <template v-else>
            <a href="/login">登录</a>
            <a href="/register">注册</a>
          </template>
        </nav>
      </div>
    </header>
    <main>
      <router-view />
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from './stores/user'
import { getCartList } from './apis/portal'

const userStore = useUserStore()
const router = useRouter()
const keyword = ref('')
const cartCount = ref(0)

function goSearch() {
  if (keyword.value.trim()) {
    router.push('/products?keyword=' + encodeURIComponent(keyword.value.trim()))
  }
}

onMounted(async () => {
  if (userStore.isLoggedIn) {
    try { getCartList().then((res: any) => {
      if (res.data) cartCount.value = Array.isArray(res.data) ? res.data.length : 0
    }) } catch {}
  }
})
</script>