<template>
  <div class="container" style="padding-top: 24px;">
    <h1 style="font-size: 24px; margin-bottom: 20px;">📋 我的订单</h1>

    <div v-if="!userStore.isLoggedIn" style="text-align: center; padding: 80px;">
      <p style="font-size: 18px; color: #999; margin-bottom: 16px;">请先登录</p>
      <router-link to="/login" class="btn btn-primary">去登录</router-link>
    </div>

    <div v-else-if="loading" class="loading">加载中...</div>

    <div v-else-if="orders.length === 0" class="empty-cart">
      <div style="font-size: 64px; margin-bottom: 16px;">📦</div>
      暂无订单，<router-link to="/" style="color: #ff4757;">去购物</router-link>
    </div>

    <div v-else>
      <div v-for="o in orders" :key="o.id" class="order-card">
        <div class="order-header">
          <span class="order-sn">订单号：{{ o.orderSn }}</span>
          <span class="order-status" :style="{ color: statusColor(o.status) }">{{ statusText(o.status) }}</span>
        </div>
        <!-- 商品列表 -->
        <div v-if="o.orderItemList" class="order-items">
          <div v-for="item in o.orderItemList" :key="item.id" class="order-item">
            <span class="oi-name">{{ item.productName || '商品ID:' + item.productId }}</span>
            <span class="oi-price">¥{{ item.productPrice }} x{{ item.productQuantity }}</span>
            <span class="oi-real">实付 ¥{{ item.realAmount }}</span>
          </div>
        </div>
        <div class="order-footer">
          <span class="order-time">{{ o.createTime }}</span>
          <span class="order-promo" v-if="o.promotionInfo">{{ o.promotionInfo }}</span>
          <div style="display: flex; gap: 8px; align-items: center;">
            <button v-if="o.status===0" class="btn btn-primary" style="padding:4px 16px; font-size:13px;"
              @click="$router.push('/pay?orderSn='+o.orderSn+'&amount='+(o.payAmount||o.totalAmount)+'&count='+(o.orderItemList?.length||1))">
              💳 付款
            </button>
            <button v-if="o.status===0" class="btn btn-danger" style="padding:4px 16px; font-size:13px;"
              @click="handleDelete(o)">
              ❌ 删除
            </button>
            <button v-if="o.status===3||o.status===4" class="btn btn-danger" style="padding:4px 16px; font-size:13px;"
              @click="handleDelete(o)">
              🗑️ 删除
            </button>
            <span class="order-total">¥{{ o.payAmount || o.totalAmount }}</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useUserStore } from '../stores/user'
import { getOrderList, deleteOrder } from '../apis/portal'

const userStore = useUserStore()
const orders = ref<any[]>([])
const loading = ref(true)

async function fetchOrders() {
  try {
    const res: any = await getOrderList({ status: -1, pageNum: 1, pageSize: 10 })
    orders.value = (res.data?.list || res.data || [])
  } catch {} finally { loading.value = false }
}

function statusText(s: number) {
  const map: any = { 0: '待付款', 1: '待发货', 2: '已发货', 3: '已完成', 4: '已关闭' }
  return map[s] || '未知'
}

function statusColor(s: number) {
  const map: any = { 0: '#fa8c16', 1: '#1677ff', 2: '#1677ff', 3: '#52c41a', 4: '#999' }
  return map[s] || '#999'
}

onMounted(async () => {
  if (!userStore.isLoggedIn) { loading.value = false; return }
  await fetchOrders()
})

async function handleDelete(o: any) {
  if (!confirm('确定要删除该订单吗？')) return
  try {
    await deleteOrder(o.id)
    await fetchOrders()
  } catch {}
}
</script>

<style scoped>
.order-card {
  background: #fff;
  border-radius: 12px;
  padding: 0;
  margin-bottom: 16px;
  box-shadow: 0 1px 4px rgba(0,0,0,.06);
  overflow: hidden;
}
.order-header {
  display: flex;
  justify-content: space-between;
  padding: 14px 20px;
  background: #fafafa;
  border-bottom: 1px solid #f0f0f0;
  font-size: 14px;
}
.order-sn { color: #666; }
.order-status { font-weight: 600; }
.order-items { padding: 12px 20px; }
.order-item {
  display: flex;
  justify-content: space-between;
  padding: 8px 0;
  font-size: 14px;
  border-bottom: 1px dashed #f5f5f5;
}
.order-item:last-child { border-bottom: none; }
.oi-name { flex: 1; color: #333; }
.oi-price { color: #888; margin: 0 16px; }
.oi-real { color: #ff4757; font-weight: 600; }
.order-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 20px;
  border-top: 1px solid #f0f0f0;
  font-size: 13px;
  color: #888;
}
.order-total { font-size: 16px; color: #ff4757; }
.order-total strong { font-size: 18px; }
.order-promo { color: #52c41a; }
.order-time { font-size: 12px; }
</style>