import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import * as api from '../apis/portal'
import router from '../router'

export const useUserStore = defineStore('user', () => {
  const user = ref<any>(JSON.parse(localStorage.getItem('portal_user') || 'null'))
  const token = ref(localStorage.getItem('portal_token') || '')

  const isLoggedIn = computed(() => !!token.value)

  async function doLogin(username: string, password: string) {
    const res: any = await api.login({ username, password })
    if (res.data?.token) {
      token.value = res.data.token
      user.value = res.data
      localStorage.setItem('portal_token', res.data.token)
      if (res.data.refreshToken) {
        localStorage.setItem('portal_refresh_token', res.data.refreshToken)
      }
      localStorage.setItem('portal_user', JSON.stringify(res.data))
    }
    return res
  }

  async function doRegister(data: any) {
    const res: any = await api.register(data)
    return res
  }

  function logout() {
    token.value = ''
    user.value = null
    localStorage.removeItem('portal_token')
    localStorage.removeItem('portal_refresh_token')
    localStorage.removeItem('portal_user')
    router.push('/')
  }

  return { user, token, isLoggedIn, doLogin, doRegister, logout }
})