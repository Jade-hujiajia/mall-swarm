<template>
  <div class="register-page">
    <div class="register-card">
      <h2>📝 注册 Mall 商城</h2>

      <!-- 错误提示 -->
      <div v-if="error" class="alert-error">{{ error }}</div>

      <form @submit.prevent="handleRegister">
        <!-- 用户名 -->
        <div class="form-group">
          <label>用户名</label>
          <input
            v-model="form.username"
            placeholder="请输入用户名"
            maxlength="20"
            autocomplete="username"
            @input="onUsernameInput"
          />
          <span v-if="usernameChecking" class="check-hint checking">⏳ 检查中...</span>
          <span v-else-if="usernameValid === true" class="check-hint ok">✅ 用户名可用</span>
          <span v-else-if="usernameValid === false" class="check-hint fail">❌ 用户名已被注册</span>
        </div>

        <!-- 密码 -->
        <div class="form-group">
          <label>密码</label>
          <input
            v-model="form.password"
            type="password"
            placeholder="请输入密码（至少6位）"
            autocomplete="new-password"
            @input="clearError"
          />
        </div>

        <!-- 确认密码 -->
        <div class="form-group">
          <label>确认密码</label>
          <input
            v-model="form.confirmPassword"
            type="password"
            placeholder="请再次输入密码"
            autocomplete="new-password"
            @input="clearError"
          />
        </div>

        <!-- 手机号 + 验证码 -->
        <div class="form-group">
          <label>手机号</label>
          <div class="phone-row">
            <input
              v-model="form.telephone"
              placeholder="请输入手机号"
              maxlength="11"
              class="phone-input"
              @input="clearError"
            />
            <button
              type="button"
              class="btn-code"
              :disabled="codeBtnDisabled"
              @click="sendCode"
            >
              {{ codeBtnText }}
            </button>
          </div>
        </div>

        <!-- 验证码 -->
        <div class="form-group">
          <label>短信验证码</label>
          <input
            v-model="form.authCode"
            placeholder="请输入6位验证码"
            maxlength="6"
            @input="clearError"
          />
          <span v-if="devMode" class="dev-hint">
            💡 开发模式：点击"获取验证码"后，验证码会直接返回（见弹窗）
          </span>
        </div>

        <!-- 协议 -->
        <div class="agreement">
          <input type="checkbox" v-model="agreed" id="agree" />
          <label for="agree">同意《用户协议》和《隐私政策》</label>
        </div>

        <!-- 注册按钮 -->
        <button
          type="submit"
          class="btn-register"
          :disabled="registering"
        >
          {{ registering ? '注册中...' : '立即注册' }}
        </button>
      </form>

      <p class="footer-link">
        已有账号？<router-link to="/login">去登录</router-link>
      </p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, watch } from 'vue'
import { useRouter } from 'vue-router'
import { register, getAuthCode, checkUsername } from '../apis/portal'

const router = useRouter()

const form = reactive({
  username: '',
  password: '',
  confirmPassword: '',
  telephone: '',
  authCode: ''
})

const agreed = ref(false)
const error = ref('')
const registering = ref(false)
const devMode = ref(import.meta.env.DEV)

// 用户名实时校验
const usernameChecking = ref(false)
const usernameValid = ref<boolean | null>(null)
let checkTimer: any = null

function onUsernameInput() {
  clearError()
  usernameValid.value = null
  const name = form.username.trim()
  if (name.length < 2) return

  // 防抖 500ms
  clearTimeout(checkTimer)
  checkTimer = setTimeout(async () => {
    usernameChecking.value = true
    try {
      const res: any = await checkUsername(name)
      // res.data = true 表示已存在
      usernameValid.value = !res.data
    } catch {
      usernameValid.value = null
    } finally {
      usernameChecking.value = false
    }
  }, 500)
}

// 验证码倒计时
const countdown = ref(0)
let timer: any = null

const codeBtnDisabled = ref(false)

const codeBtnText = ref('获取验证码')

function clearError() {
  error.value = ''
}

async function sendCode() {
  // 校验手机号
  if (!/^1[3-9]\d{9}$/.test(form.telephone)) {
    error.value = '请输入正确的手机号'
    return
  }

  codeBtnDisabled.value = true
  error.value = ''

  try {
    const res: any = await getAuthCode(form.telephone)

    if (devMode.value && res.data) {
      // 开发模式：验证码直接返回，自动填入
      form.authCode = res.data
      alert(`📱 验证码已自动填入：${res.data}`)
    }

    // 开始 60 秒倒计时
    countdown.value = 60
    codeBtnText.value = `${countdown.value}s 后重试`
    timer = setInterval(() => {
      countdown.value--
      codeBtnText.value = `${countdown.value}s 后重试`
      if (countdown.value <= 0) {
        clearInterval(timer)
        codeBtnDisabled.value = false
        codeBtnText.value = '获取验证码'
      }
    }, 1000)
  } catch (e: any) {
    error.value = e?.message || '验证码发送失败'
    codeBtnDisabled.value = false
  }
}

async function handleRegister() {
  // 表单校验
  if (!form.username.trim()) {
    error.value = '请输入用户名'
    return
  }
  if (form.username.trim().length < 2) {
    error.value = '用户名至少2个字符'
    return
  }
  if (!form.password || form.password.length < 6) {
    error.value = '密码至少6位'
    return
  }
  if (form.password !== form.confirmPassword) {
    error.value = '两次输入的密码不一致'
    return
  }
  if (!/^1[3-9]\d{9}$/.test(form.telephone)) {
    error.value = '请输入正确的手机号'
    return
  }
  if (!form.authCode || form.authCode.length < 4) {
    error.value = '请输入验证码'
    return
  }
  if (usernameValid.value === false) {
    error.value = '该用户名已被注册，请更换'
    return
  }
  if (!agreed.value) {
    error.value = '请先同意用户协议'
    return
  }

  registering.value = true
  error.value = ''

  try {
    await register({
      username: form.username.trim(),
      password: form.password,
      telephone: form.telephone,
      authCode: form.authCode
    })

    alert('🎉 注册成功！请登录')
    router.push('/login')
  } catch (e: any) {
    error.value = e?.message || '注册失败，请重试'
  } finally {
    registering.value = false
  }
}
</script>

<style scoped>
.register-page {
  min-height: calc(100vh - 64px);
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
  padding: 40px 20px;
}

.register-card {
  width: 100%;
  max-width: 420px;
  background: #fff;
  border-radius: 16px;
  padding: 40px 36px;
  box-shadow: 0 8px 32px rgba(0,0,0,.08);
}

.register-card h2 {
  text-align: center;
  font-size: 22px;
  margin-bottom: 28px;
  color: #1a1a2e;
}

.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  font-size: 13px;
  font-weight: 600;
  color: #555;
  margin-bottom: 6px;
}

.form-group input {
  width: 100%;
  padding: 11px 14px;
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  font-size: 14px;
  transition: border-color .2s;
  box-sizing: border-box;
}

.form-group input:focus {
  outline: none;
  border-color: #ff4757;
  box-shadow: 0 0 0 3px rgba(255,71,87,.1);
}

.phone-row {
  display: flex;
  gap: 10px;
}

.phone-input {
  flex: 1;
}

.btn-code {
  white-space: nowrap;
  padding: 0 16px;
  background: #ff4757;
  color: #fff;
  border: none;
  border-radius: 8px;
  font-size: 13px;
  cursor: pointer;
  min-width: 110px;
}

.btn-code:disabled {
  background: #ccc;
  cursor: not-allowed;
}

.dev-hint {
  display: block;
  margin-top: 6px;
  font-size: 12px;
  color: #fa8c16;
}

.check-hint {
  display: block;
  margin-top: 5px;
  font-size: 12px;
}
.check-hint.checking { color: #1677ff; }
.check-hint.ok { color: #52c41a; }
.check-hint.fail { color: #ff4d4f; }

.agreement {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  color: #888;
  margin-bottom: 24px;
}

.btn-register {
  width: 100%;
  padding: 13px;
  background: linear-gradient(135deg, #ff4757, #ff6b81);
  color: #fff;
  border: none;
  border-radius: 8px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: opacity .2s;
}

.btn-register:hover { opacity: .9; }
.btn-register:disabled { opacity: .6; cursor: not-allowed; }

.alert-error {
  background: #fff2f0;
  border: 1px solid #ffccc7;
  color: #ff4d4f;
  padding: 10px 14px;
  border-radius: 8px;
  font-size: 13px;
  margin-bottom: 20px;
  text-align: center;
}

.footer-link {
  text-align: center;
  margin-top: 20px;
  font-size: 14px;
  color: #999;
}

.footer-link a {
  color: #ff4757;
  font-weight: 500;
}
</style>