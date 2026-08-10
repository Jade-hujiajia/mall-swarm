<template>
  <div class="container" style="padding-top: 24px;">
    <!-- 广告横幅 -->
    <div style="background: linear-gradient(135deg, #ff4757, #ff6b81); color:#fff; padding: 40px; border-radius: 12px; margin-bottom: 24px;">
      <h1 style="font-size: 32px; margin-bottom: 8px;">🎉 618 年中大促</h1>
      <p style="font-size: 16px; opacity: .9;">海量好货低至 5 折，满 199 减 50</p>
    </div>

    <!-- 分类导航 -->
    <div style="display: flex; gap: 12px; margin-bottom: 24px; flex-wrap: wrap;" v-if="categories.length">
      <span v-for="c in categories" :key="c.id"
        style="padding: 6px 16px; background: #fff; border-radius: 20px; cursor: pointer; font-size: 13px;"
        :style="c.id === activeCate ? 'background:#ff4757; color:#fff' : ''"
        @click="activeCate = c.id; loadProducts()">
        {{ c.name }}
      </span>
    </div>

    <!-- 商品列表 -->
    <h2 style="font-size: 20px; margin-bottom: 12px;">🔥 热销商品</h2>
    <div v-if="loading" class="loading">加载中...</div>
    <div v-else-if="error" class="error">{{ error }}</div>
    <div v-else class="product-grid">
      <div v-for="p in products" :key="p.id" class="product-card" @click="goDetail(p.id)">
        <div class="product-card-img">📦</div>
        <div class="product-card-info">
          <div class="product-card-name">{{ p.name }}</div>
          <div class="product-card-price">
            ¥{{ p.price }}
            <span class="original" v-if="p.originalPrice">¥{{ p.originalPrice }}</span>
          </div>
          <div style="color: #999; font-size: 12px; margin-top: 4px;">已售 {{ p.sale || 0 }}</div>
        </div>
      </div>
    </div>

    <!-- 推荐品牌 -->
    <h2 style="font-size: 20px; margin: 32px 0 12px;">🏷️ 推荐品牌</h2>
    <div style="display: flex; gap: 12px; flex-wrap: wrap; margin-bottom: 40px;" v-if="brands.length">
      <div v-for="b in brands" :key="b.id"
        style="background: #fff; padding: 16px 32px; border-radius: 8px; text-align: center; min-width: 120px;">
        <div style="font-size: 32px; margin-bottom: 4px;">🏪</div>
        <div style="font-weight: 600;">{{ b.name }}</div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { searchPortalProducts, getRecommendBrands, getCategoryTree, searchProducts } from '../apis/portal'

const route = useRoute()
const router = useRouter()
const products = ref<any[]>([])
const brands = ref<any[]>([])
const categories = ref<any[]>([])
const activeCate = ref(0)
const loading = ref(true)
const error = ref('')

async function loadProducts() {
  loading.value = true; error.value = '';
  try {
    const kw = route.query.keyword as string
    let res: any
    if (kw) {
      res = await searchProducts(kw)
      products.value = res.data?.data || res.data || []
    } else {
      res = await searchPortalProducts({ pageNum: 1, pageSize: 20,
        ...(activeCate.value ? { productCategoryId: activeCate.value } : {}) })
      products.value = res.data?.list || res.data || []
    }
  } catch (e: any) {
    error.value = e.message || '加载失败，请确认后端服务已启动'
  } finally {
    loading.value = false
  }
}

function goDetail(id: number) {
  router.push('/product/' + id)
}

onMounted(async () => {
  await loadProducts()
  try {
    const res: any = await getRecommendBrands({ pageNum: 1, pageSize: 8 })
    brands.value = res.data?.list || res.data || []
  } catch {}
  try {
    const res: any = await getCategoryTree()
    categories.value = res.data || []
  } catch {}
})
</script>