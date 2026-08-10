<template>
  <div style="max-width: 500px; margin: 80px auto; text-align: center;">
    <div style="font-size: 64px; margin-bottom: 16px;">✅</div>
    <h1 style="font-size: 24px; margin-bottom: 8px;">支付成功！</h1>
    <p style="color: #888; margin-bottom: 32px;">感谢您的购买，订单已支付</p>
    <div style="display: flex; gap: 12px; justify-content: center;">
      <router-link to="/orders" class="btn btn-primary">查看订单</router-link>
      <router-link to="/" style="padding:10px 24px; border:1px solid #ddd; border-radius:6px;">继续购物</router-link>
    </div>
  </div>
</template>
