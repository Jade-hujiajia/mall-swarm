<template>
  <div class="container" style="padding-top: 24px;">
    <h1 style="font-size: 24px; margin-bottom: 20px;">🛍️ 购物车</h1>

    <div v-if="!userStore.isLoggedIn" style="text-align: center; padding: 80px;">
      <p style="font-size: 18px; color: #999; margin-bottom: 16px;">请先登录</p>
      <a href="/login" class="btn btn-primary">去登录</a>
    </div>

    <div v-else-if="loading" class="loading">加载中...</div>

    <div v-else-if="items.length === 0" class="empty-cart">
      <div style="font-size: 64px; margin-bottom: 16px;">🛒</div>
      购物车是空的，<a href="/" style="color: #ff4757;">去逛逛</a>
    </div>

    <div v-else>
      <div v-for="item in items" :key="item.id"
        style="display: flex; align-items: center; gap: 20px; background: #fff; padding: 16px; border-radius: 8px; margin-bottom: 12px;">
        <div style="width: 80px; height: 80px; background: #f0f0f0; border-radius: 8px; display: flex; align-items: center; justify-content: center; font-size: 36px;">📦</div>
        <div style="flex: 1;">
          <div style="font-weight: 600; font-size: 16px;">{{ item.productName }}</div>
          <div style="color: #ff4757; font-size: 18px; font-weight: 700; margin-top: 4px;">¥{{ item.price }}</div>
        </div>
        <div style="display: flex; align-items: center; gap: 8px;">
          <button @click="changeQty(item, -1)" style="width: 30px; height: 30px; border: 1px solid #ddd; background: #fff; border-radius: 4px; cursor: pointer;">-</button>
          <span style="width: 40px; text-align: center; font-size: 16px;">{{ item.quantity }}</span>
          <button @click="changeQty(item, 1)" style="width: 30px; height: 30px; border: 1px solid #ddd; background: #fff; border-radius: 4px; cursor: pointer;">+</button>
        </div>
        <div style="color: #ff4757; font-size: 20px; font-weight: 700; min-width: 100px; text-align: right;">
          ¥{{ (item.price * item.quantity).toFixed(2) }}
        </div>
        <button @click="removeItem(item)" style="background: none; border: none; color: #ccc; font-size: 20px; cursor: pointer;">✕</button>
      </div>

      <!-- 收货地址选择 -->
      <div style="margin-top: 24px; background: #fff; padding: 20px; border-radius: 8px;">
        <h3 style="margin-bottom: 12px;">📍 选择收货地址</h3>
        <div v-if="addressLoading" style="color: #999;">加载地址中...</div>
        <div v-else-if="addresses.length === 0" style="color: #ff4757;">
          还没有收货地址，请先去<a href="/profile" style="color: #4096ff;">个人信息</a>添加
        </div>
        <div v-else style="display: flex; flex-direction: column; gap: 8px;">
          <label v-for="addr in addresses" :key="addr.id" class="addr-option"
            :class="{ selected: selectedAddrId === addr.id }">
            <input type="radio" v-model="selectedAddrId" :value="addr.id" />
            <span>
              <strong>{{ addr.name }}</strong> {{ addr.phoneNumber }}
              <br><small style="color: #888;">{{ addr.province }} {{ addr.city }} {{ addr.region }} {{ addr.detailAddress }}</small>
              <span v-if="addr.defaultStatus === 1" style="color: #ff4757; font-size: 11px; margin-left: 4px;">[默认]</span>
            </span>
          </label>
        </div>
        <div style="text-align: right; margin-top: 16px; padding-top: 16px; border-top: 1px solid #f0f0f0;">
          <span style="font-size: 16px;">合计：</span>
          <span style="font-size: 24px; color: #ff4757; font-weight: 700;">¥{{ total.toFixed(2) }}</span>
          <br><br>
          <button class="btn btn-primary" style="font-size: 16px; padding: 12px 48px;"
            :disabled="!selectedAddrId || addresses.length === 0 || submitting"
            @click="checkout">
            {{ submitting ? '提交中...' : '💳 提交订单' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useUserStore } from '../stores/user'
import { getCartList, getCartProduct, updateCartItem, deleteCartItems, createOrder } from '../apis/portal'
import { getAddressList, type Address } from '../apis/profile'
import { useRouter } from 'vue-router'

const userStore = useUserStore()
const router = useRouter()
const items = ref<any[]>([])
const loading = ref(true)
const addresses = ref<Address[]>([])
const addressLoading = ref(false)
const selectedAddrId = ref<number | null>(null)
const submitting = ref(false)

const total = computed(() => items.value.reduce((s, i) => s + i.price * i.quantity, 0))

async function loadCart() {
  loading.value = true
  try {
    const res: any = await getCartList()
    const cartItems = res.data || []
    const enriched = await Promise.all(
      cartItems.map(async (item: any) => {
        try {
          const pRes: any = await getCartProduct(item.productId)
          const p = pRes.data || {}
          return {
            ...item,
            productName: p.name,
            price: p.price,
            pic: p.pic,
            stock: p.stock
          }
        } catch {
          return { ...item, productName: '商品已下架', price: 0 }
        }
      })
    )
    items.value = enriched
  } catch {}
  finally { loading.value = false }
}

async function loadAddresses() {
  addressLoading.value = true
  try {
    const res: any = await getAddressList()
    addresses.value = res.data || []
    // 默认选中默认地址
    if (!selectedAddrId.value && addresses.value.length) {
      const def = addresses.value.find(a => a.defaultStatus === 1)
      selectedAddrId.value = def?.id || addresses.value[0].id || null
    }
  } catch {} finally { addressLoading.value = false }
}

async function changeQty(item: any, delta: number) {
  const newQty = item.quantity + delta
  if (newQty < 1) return
  try {
    await updateCartItem({ id: item.id, quantity: newQty })
    item.quantity = newQty
  } catch {}
}

async function removeItem(item: any) {
  try {
    await deleteCartItems([item.id])
    items.value = items.value.filter(i => i.id !== item.id)
  } catch {}
}

async function checkout() {
  if (!selectedAddrId.value) {
    alert('请选择收货地址')
    return
  }
  submitting.value = true
  try {
    const res: any = await createOrder({
      memberReceiveAddressId: selectedAddrId.value,
      cartIds: items.value.map((i: any) => i.id)
    })
    items.value = []
    // 下单成功后跳转到支付页
    const orderData = res.data?.order || res.data || {}
    const orderSn = orderData.orderSn || ''
    const amount = orderData.payAmount || orderData.totalAmount || total.value
    const count = res.data?.orderItemList?.length || items.value.length || 1
    router.push('/pay?orderSn=' + orderSn + '&amount=' + amount + '&count=' + count)
  } catch (e: any) { alert(e?.message || '下单失败') }
  finally { submitting.value = false }
}

onMounted(() => {
  loadCart()
  loadAddresses()
})
</script>

<style scoped>
.addr-option {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 12px;
  border: 2px solid #f0f0f0;
  border-radius: 8px;
  cursor: pointer;
  transition: border-color .2s;
}
.addr-option:hover { border-color: #ff9999; }
.addr-option.selected { border-color: #ff4757; background: #fff5f5; }
.addr-option input[type="radio"] { margin-top: 3px; accent-color: #ff4757; }
</style>