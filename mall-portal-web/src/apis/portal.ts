import http from '../utils/http'
import axios from 'axios'

const GW = 'http://localhost:8201'

// ========== 首页 ==========
export function getHomeContent() {
  return http({ url: '/home/content', method: 'get' })
}

// ========== 商品 ==========
export function searchPortalProducts(params: any) {
  return http({ url: '/product/search', method: 'get', params })
}

export function getProductDetail(id: number) {
  return http({ url: '/product/detail/' + id, method: 'get' })
}

export function getCategoryTree() {
  return http({ url: '/product/categoryTreeList', method: 'get' })
}

// ========== 品牌 ==========
export function getRecommendBrands(params: any) {
  return http({ url: '/brand/recommendList', method: 'get', params })
}

// ========== 搜索（走 mall-search 服务） ==========
export function searchProducts(keyword: string, pageNum = 1, pageSize = 20) {
  return axios({
    url: GW + '/mall-search/esProduct/search/simple',
    method: 'get',
    params: { keyword, pageNum, pageSize }
  })
}

// ========== 登录/注册 ==========
export function login(data: { username: string; password: string }) {
  const params = new URLSearchParams()
  params.append('username', data.username)
  params.append('password', data.password)
  return http({ url: '/sso/login', method: 'post', data: params })
}

export function register(data: { username: string; password: string; telephone: string; authCode: string }) {
  const params = new URLSearchParams()
  params.append('username', data.username)
  params.append('password', data.password)
  params.append('telephone', data.telephone)
  params.append('authCode', data.authCode)
  return http({ url: '/sso/register', method: 'post', data: params })
}

export function getAuthCode(telephone: string) {
  return http({ url: '/sso/getAuthCode', method: 'get', params: { telephone } })
}

export function checkUsername(username: string) {
  return http({ url: '/sso/checkUsername', method: 'get', params: { username } })
}

// ========== 购物车 ==========
export function getCartList() {
  return http({ url: '/cart/list', method: 'get' })
}

export function getCartProduct(productId: number) {
  return http({ url: '/cart/getProduct/' + productId, method: 'get' })
}

export function addToCart(productId: number, quantity: number) {
  return http({ url: '/cart/add', method: 'post', data: { productId, quantity } })
}

export function updateCartItem(data: any) {
  return http({ url: '/cart/update/quantity', method: 'get', params: data })
}

export function deleteCartItems(ids: number[]) {
  return http({ url: '/cart/delete', method: 'post', params: { ids: ids.join(',') } })
}

// ========== 订单 ==========
export function getOrderList(params: { status?: number; pageNum?: number; pageSize?: number }) {
  const p = { status: params.status ?? -1, pageNum: params.pageNum ?? 1, pageSize: params.pageSize ?? 10 }
  return http({ url: '/order/list', method: 'get', params: p })
}

export function createOrder(data: { memberReceiveAddressId: number; cartIds: number[]; couponId?: number; payType?: number; useIntegration?: number }) {
  return http({ url: '/order/generateOrder', method: 'post', data })
}

export function deleteOrder(orderId: number) {
  return http({ url: '/order/deleteOrder', method: 'post', params: { orderId } })
}