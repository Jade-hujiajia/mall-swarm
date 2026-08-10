<template>
  <div class="container" style="padding-top: 24px;">
    <!-- 搜索 + 排序 -->
    <div style="display: flex; gap: 12px; margin-bottom: 20px; align-items: center;">
      <input v-model="keyword" @keyup.enter="search" placeholder="搜索商品..."
        style="flex:1; padding: 10px 16px; border: 2px solid #ff4757; border-radius: 8px; font-size: 14px; outline: none;">
      <button @click="search" class="btn btn-primary">搜索</button>
    </div>

    <!-- 排序栏 -->
    <div style="display: flex; gap: 0; margin-bottom: 16px; background:#fff; border-radius: 8px; overflow: hidden;">
      <button v-for="(t,i) in tabs" :key="i" @click="sortBy(i)"
        :style="{flex:1, padding:'10px', border:'none', cursor:'pointer', fontSize:'14px',
          background: sortIndex===i?'#ff4757':'#fff', color: sortIndex===i?'#fff':'#333'}">
        {{ t }} {{ i===2 ? (priceOrder===1?'↑':'↓') : '' }}
      </button>
    </div>

    <!-- 商品列表 -->
    <div v-if="loading" class="loading">加载中...</div>
    <div v-else class="product-grid">
      <div v-for="p in products" :key="p.id" class="product-card" @click="$router.push('/product/'+p.id)">
        <div class="product-card-img">📦</div>
        <div class="product-card-info">
          <div class="product-card-name">{{ p.name }}</div>
          <div class="product-card-price">¥{{ p.price }} <span class="original">已售{{ p.sale||0 }}</span></div>
        </div>
      </div>
    </div>
    <div v-if="!loading && products.length===0" style="text-align:center; padding:60px; color:#999;">没有找到商品</div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { searchPortalProducts } from '../apis/portal'

const route = useRoute()
const keyword = ref((route.query.keyword as string) || '')
const products = ref<any[]>([])
const loading = ref(true)
const sortIndex = ref(0)
const priceOrder = ref(1)
const tabs = ['综合排序', '销量优先', '价格']

function sortBy(i: number) {
  if (i === 2) priceOrder.value = sortIndex.value === 2 ? (priceOrder.value === 1 ? 2 : 1) : 1
  sortIndex.value = i; search()
}

async function search() {
  loading.value = true
  try {
    const params: any = { pageNum: 1, pageSize: 30, keyword: keyword.value }
    if (sortIndex.value === 1) params.sort = 1
    if (sortIndex.value === 2) params.sort = priceOrder.value === 1 ? 2 : 3
    const res: any = await searchPortalProducts(params)
    products.value = res.data?.list || res.data || []
  } catch {} finally { loading.value = false }
}

onMounted(search)
</script>
