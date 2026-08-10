<template>
  <div style="max-width: 500px; margin: 40px auto;">
    <div v-if="loading" class="loading">加载中...</div>
    <div v-else class="pay-card">
      <h2 style="text-align:center; margin-bottom: 24px;">💳 支付订单</h2>
      <div style="text-align:center; margin-bottom: 24px;">
        <span style="color:#888;">支付金额</span><br>
        <span style="font-size:36px; color:#ff4757; font-weight:700;">¥{{ order.payAmount || order.totalAmount }}</span>
      </div>
      <div style="background:#f5f5f5; padding:16px; border-radius:8px; margin-bottom:20px;">
        <div><strong>订单号：</strong>{{ order.orderSn }}</div>
        <div><strong>商品：</strong>{{ orderItemCount }} 件</div>
      </div>

      <div style="margin-bottom: 24px;">
        <label class="pay-option selected">
          <input type="radio" v-model="payType" :value="1" checked> 💙 支付宝支付
        </label>
        <label class="pay-option" style="opacity:.5">
          <input type="radio" :value="2" disabled> 💚 微信支付（开发中）
        </label>
      </div>

      <button class="btn btn-primary" style="width:100%; padding:14px; font-size:16px;" @click="doPay" :disabled="paying">
        {{ paying ? '跳转中...' : '确认支付 ¥' + (order.payAmount || order.totalAmount) }}
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getOrderList } from '../apis/portal'

const route = useRoute()
const router = useRouter()
const order = ref<any>({})
const orderItemCount = ref(0)
const payType = ref(1)
const paying = ref(false)
const loading = ref(true)

onMounted(async () => {
  const orderId = route.query.orderId
  const amount = route.query.amount
  const orderSn = route.query.orderSn
  if (orderSn) order.value = { orderSn, payAmount: amount }
  orderItemCount.value = Number(route.query.count) || 1
  loading.value = false
})

function doPay() {
  paying.value = true
  const outTradeNo = order.value.orderSn
  const totalAmount = order.value.payAmount || order.value.totalAmount
  const subject = 'Mall商城订单'
  const payUrl = `http://localhost:8201/mall-portal/alipay/pay?outTradeNo=${outTradeNo}&totalAmount=${totalAmount}&subject=${encodeURIComponent(subject)}`
  window.location.href = payUrl
}
</script>

<style scoped>
.pay-card { background:#fff; padding: 32px; border-radius: 12px; box-shadow: 0 2px 12px rgba(0,0,0,.08); }
.pay-option { display: flex; align-items: center; gap: 10px; padding: 14px; border: 2px solid #f0f0f0; border-radius: 8px; margin-bottom: 10px; cursor: pointer; }
.pay-option.selected { border-color: #ff4757; background: #fff5f5; }
</style>
