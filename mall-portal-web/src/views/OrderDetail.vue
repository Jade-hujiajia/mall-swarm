<template>
  <div class="container" style="padding-top: 24px;">
    <div v-if="loading" class="loading">加载中...</div>
    <div v-else class="order-detail">
      <div class="od-header">
        <h2>{{ statusText(order.status) }}</h2>
        <p style="color:#888;">订单号：{{ order.orderSn }}</p>
        <p style="color:#888;">{{ order.createTime }}</p>
      </div>

      <!-- 收货地址 -->
      <div class="od-section">
        <h4>📍 收货信息</h4>
        <p>{{ order.receiverName }} {{ order.receiverPhone }}</p>
        <p style="color:#888;">{{ order.receiverProvince }}{{ order.receiverCity }}{{ order.receiverRegion }} {{ order.receiverDetailAddress }}</p>
      </div>

      <!-- 商品列表 -->
      <div class="od-section">
        <h4>📦 商品信息</h4>
        <div v-for="item in order.orderItemList" :key="item.id" class="od-item">
          <span class="oi-name">{{ item.productName || '商品' }}</span>
          <span class="oi-qty">x{{ item.productQuantity }}</span>
          <span class="oi-price">¥{{ item.realAmount || item.productPrice }}</span>
        </div>
      </div>

      <!-- 金额 -->
      <div class="od-section">
        <div class="od-row"><span>商品总额</span><span>¥{{ order.totalAmount }}</span></div>
        <div class="od-row" v-if="order.promotionAmount > 0"><span>优惠</span><span style="color:#52c41a;">-¥{{ order.promotionAmount }}</span></div>
        <div class="od-row"><span>运费</span><span>¥{{ order.freightAmount || 0 }}</span></div>
        <div class="od-row" style="font-weight:700; font-size:16px; border-top:1px solid #f0f0f0; padding-top:8px; margin-top:8px;">
          <span>实付款</span><span style="color:#ff4757;">¥{{ order.payAmount || order.totalAmount }}</span>
        </div>
      </div>

      <!-- 支付按钮 -->
      <div v-if="order.status === 0" style="text-align:center; margin-top:20px;">
        <button class="btn btn-primary" style="padding:12px 48px; font-size:16px;"
          @click="$router.push('/pay?orderSn='+order.orderSn+'&amount='+(order.payAmount||order.totalAmount)+'&count='+(order.orderItemList?.length||1))">
          💳 去支付
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { getOrderList } from '../apis/portal'

const route = useRoute()
const order = ref<any>({})
const loading = ref(true)

function statusText(s: number) {
  return {0:'待付款',1:'待发货',2:'已发货',3:'已完成',4:'已关闭'}[s] || '未知'
}

onMounted(async () => {
  try {
    const res: any = await getOrderList({ status: -1, pageNum: 1, pageSize: 100 })
    const list = res.data?.list || res.data || []
    order.value = list.find((o: any) => String(o.id) === String(route.params.id)) || list[0] || {}
  } catch {} finally { loading.value = false }
})
</script>

<style scoped>
.order-detail { max-width: 700px; margin: 0 auto; }
.od-header { background:#fff; padding:24px; border-radius:12px; margin-bottom:12px; text-align:center; }
.od-section { background:#fff; padding:20px; border-radius:12px; margin-bottom:12px; }
.od-section h4 { margin-bottom:12px; font-size:15px; }
.od-item { display:flex; justify-content:space-between; padding:8px 0; font-size:14px; border-bottom:1px dashed #f5f5f5; }
.od-item:last-child { border:none; }
.oi-name { flex:1; }
.oi-qty { color:#888; margin:0 16px; }
.oi-price { font-weight:600; }
.od-row { display:flex; justify-content:space-between; padding:6px 0; font-size:14px; }
</style>
