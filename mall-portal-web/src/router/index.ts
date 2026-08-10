import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/', name: 'home', component: () => import('../views/Home.vue') },
  { path: '/product/:id', name: 'product', component: () => import('../views/ProductDetail.vue') },
  { path: '/cart', name: 'cart', component: () => import('../views/Cart.vue') },
  { path: '/login', name: 'login', component: () => import('../views/Login.vue') },
  { path: '/register', name: 'register', component: () => import('../views/Register.vue') },
  { path: '/products', name: 'products', component: () => import('../views/ProductList.vue') },
  { path: '/orders', name: 'orders', component: () => import('../views/Orders.vue') },
  { path: '/order/:id', name: 'orderDetail', component: () => import('../views/OrderDetail.vue') },
  { path: '/pay', name: 'pay', component: () => import('../views/Pay.vue') },
  { path: '/paySuccess', name: 'paySuccess', component: () => import('../views/PaySuccess.vue') },
  { path: '/ai', name: 'ai', component: () => import('../views/AiChat.vue') },
  { path: '/profile', name: 'profile', component: () => import('../views/Profile.vue') },
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router