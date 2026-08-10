import http from '../utils/http'

// ========== 收货地址 ==========
export interface Address {
  id?: number
  name: string
  phoneNumber: string
  defaultStatus: number
  postCode: string
  province: string
  city: string
  region: string
  detailAddress: string
}

export function getAddressList() {
  return http<Address[]>({ url: '/member/address/list', method: 'get' })
}

export function getAddress(id: number) {
  return http<Address>({ url: '/member/address/' + id, method: 'get' })
}

export function addAddress(data: Address) {
  return http({ url: '/member/address/add', method: 'post', data })
}

export function updateAddress(id: number, data: Address) {
  return http({ url: '/member/address/update/' + id, method: 'post', data })
}

export function deleteAddress(id: number) {
  return http({ url: '/member/address/delete/' + id, method: 'post' })
}