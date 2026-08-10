<template>
  <div class="container" style="padding-top: 24px;">
    <div v-if="loading" class="loading">加载中...</div>
    <div v-else-if="error" class="error">{{ error }}</div>
    <div v-else style="display: flex; gap: 32px;">
      <!-- 商品大图 -->
      <div style="flex: 1; max-width: 450px;">
        <div style="width: 100%; height: 400px; background: #fff; border-radius: 12px; display: flex; align-items: center; justify-content: center; font-size: 80px;">📦</div>
      </div>
      <!-- 商品信息 -->
      <div style="flex: 1;">
        <h1 style="font-size: 24px; margin-bottom: 12px;">{{ product.name }}</h1>
        <p style="color: #999; margin-bottom: 16px;">{{ product.subTitle }}</p>
        <div style="background: #fff5f5; padding: 16px; border-radius: 8px; margin-bottom: 16px;">
          <span style="font-size: 28px; color: #ff4757; font-weight: 700;">¥{{ product.price }}</span>
          <span v-if="product.originalPrice" style="color: #999; text-decoration: line-through; margin-left: 12px;">¥{{ product.originalPrice }}</span>
        </div>
        <div style="margin-bottom: 12px; color: #666;">
          库存: {{ product.stock || 0 }} | 销量: {{ product.sale || 0 }}
        </div>
        <div style="display: flex; gap: 12px;">
          <input type="number" v-model="qty" min="1" :max="product.stock"
            style="width: 60px; padding: 10px; border: 1px solid #ddd; border-radius: 6px; text-align: center; font-size: 16px;">
          <button class="btn btn-primary" @click="doAddCart">🛒 加入购物车</button>
        </div>
        <div style="margin-top: 24px; padding: 16px; background: #fff; border-radius: 8px;">
          <h3>商品详情</h3>
          <p style="color: #999; margin-top: 8px;">{{ product.description || '暂无详情' }}</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getProductDetail, addToCart } from '../apis/portal'
import { useUserStore } from '../stores/user'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()
const product = ref<any>({})
const qty = ref(1)
const loading = ref(true)
const error = ref('')

async function doAddCart() {
  if (!userStore.isLoggedIn) {
    alert('请先登录')
    router.push('/login')
    return
  }
  try {
    await addToCart(product.value.id, qty.value)
    alert('已加入购物车！')
  } catch (e: any) { alert(e?.message || '添加失败') }
}

onMounted(async () => {
  try {
    const id = Number(route.params.id)
    const res: any = await getProductDetail(id)
    // 后端返回 data.product，取内层
    product.value = res.data?.product || res.data || {}
  } catch (e: any) { error.value = e.message || '加载失败' }
  finally { loading.value = false }
})
</script>