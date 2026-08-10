<template>
  <div style="max-width: 400px; margin: 60px auto; background:#fff; padding: 40px; border-radius: 12px; box-shadow: 0 2px 12px rgba(0,0,0,.08);">
    <h2 style="text-align: center; margin-bottom: 24px;">🔐 登录</h2>
    <div v-if="error" style="color: #ff4757; margin-bottom: 12px; text-align: center;">{{ error }}</div>
    <div style="display: flex; flex-direction: column; gap: 16px;">
      <input v-model="username" placeholder="用户名" style="padding: 12px; border: 1px solid #ddd; border-radius: 6px; font-size: 14px;">
      <input v-model="password" type="password" placeholder="密码" style="padding: 12px; border: 1px solid #ddd; border-radius: 6px; font-size: 14px;" @keyup.enter="handleLogin">
      <button class="btn btn-primary" style="width: 100%; padding: 12px;" @click="handleLogin" :disabled="loading">
        {{ loading ? '登录中...' : '登录' }}
      </button>
    </div>
    <p style="text-align: center; margin-top: 16px; color: #999; font-size: 14px;">
      还没有账号？<a href="/register" style="color: #ff4757;">去注册</a>
    </p>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'

const userStore = useUserStore()
const router = useRouter()
const username = ref('')
const password = ref('')
const loading = ref(false)
const error = ref('')

async function handleLogin() {
  if (!username.value || !password.value) {
    error.value = '请输入用户名和密码'
    return
  }
  loading.value = true; error.value = ''
  try {
    await userStore.doLogin(username.value, password.value)
    router.push('/')
  } catch (e: any) {
    error.value = e?.message || '登录失败'
  } finally {
    loading.value = false
  }
}
</script>