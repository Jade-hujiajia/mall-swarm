import axios from 'axios'

const http = axios.create({
  baseURL: '/mall-portal',
  timeout: 10000
})

let isRefreshing = false
let refreshQueue: (() => void)[] = []

// 请求拦截器：自动带 token
http.interceptors.request.use(config => {
  const token = localStorage.getItem('portal_token')
  if (token) {
    config.headers['Authorization'] = 'Bearer ' + token
  }
  return config
})

// 响应拦截器：401 自动刷新 Access Token
http.interceptors.response.use(
  res => {
    if (res.data?.code === 200) {
      return res.data
    }
    if (res.data?.code === 401) {
      localStorage.removeItem('portal_token')
      localStorage.removeItem('portal_user')
      localStorage.removeItem('portal_refresh_token')
    }
    return Promise.reject(res.data)
  },
  async err => {
    const originalRequest = err.config
    // 如果是 401 且不是刷新接口本身，尝试自动刷新
    if (err.response?.status === 401 && !originalRequest._retry && !originalRequest.url?.includes('/sso/refresh')) {
      const refreshToken = localStorage.getItem('portal_refresh_token')
      if (refreshToken) {
        if (isRefreshing) {
          // 已有刷新在进行中，排队等待
          return new Promise(resolve => {
            refreshQueue.push(() => resolve(http(originalRequest)))
          })
        }
        originalRequest._retry = true
        isRefreshing = true
        try {
          const formData = new URLSearchParams()
          formData.append('refreshToken', refreshToken)
          const res = await axios.post('/mall-portal/sso/refresh', formData)
          if (res.data?.code === 200) {
            const { token, refreshToken: newRefresh } = res.data.data
            localStorage.setItem('portal_token', token)
            if (newRefresh) localStorage.setItem('portal_refresh_token', newRefresh)
            // 重试排队的请求
            refreshQueue.forEach(cb => cb())
            refreshQueue = []
            // 重试原始请求
            originalRequest.headers['Authorization'] = 'Bearer ' + token
            return http(originalRequest)
          }
        } catch {} finally {
          isRefreshing = false
        }
      }
      // 刷新失败，清除所有 token
      localStorage.removeItem('portal_token')
      localStorage.removeItem('portal_user')
      localStorage.removeItem('portal_refresh_token')
      location.href = '/login'
    }
    return Promise.reject(err)
  }
)

export default http