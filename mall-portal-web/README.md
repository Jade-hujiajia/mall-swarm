# mall-portal-web

Mall 商城网页端（前台），Vue3 + Vite + Pinia + Axios。

**后端入口**: 所有请求经过 Vite 代理转发到 API 网关 `http://localhost:8201`。

---

## 启动

```bash
cd mall-portal-web
npm install
npm run dev
```

浏览器打开 `http://localhost:5180`

---

## 页面路由

| 路由 | 页面 | 说明 |
|------|------|------|
| `/` | 首页 | 商品列表、品牌推荐、分类筛选、搜索 |
| `/product/:id` | 商品详情 | 商品大图、价格、加入购物车 |
| `/cart` | 购物车 | 商品列表、修改数量、删除、去结算 |
| `/login` | 登录 | 用户名密码登录 |
| `/register` | 注册 | 用户名密码手机号注册 |
| `/orders` | 我的订单 | 订单列表 |

---

## API 接口清单

全部通过网关 `http://localhost:8201/mall-portal` 调用，Vite 开发服务器自动代理。

### 首页

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/home/content` | 首页内容（广告位、推荐商品） |
| GET | `/home/recommendProductList` | 首页推荐商品列表 |
| GET | `/home/productCateList/{parentId}` | 首页商品分类 |
| GET | `/home/subjectList` | 首页专题列表 |
| GET | `/home/hotProductList` | 热销商品排行 |
| GET | `/home/newProductList` | 新品推荐 |

### 商品

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/product/search` | 分页搜索商品 `?keyword=&pageNum=&pageSize=&brandId=&productCategoryId=` |
| GET | `/product/detail/{id}` | 商品详情 |
| GET | `/product/categoryTreeList` | 全部商品分类（树形） |

### 品牌

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/brand/recommendList` | 推荐品牌列表 `?pageNum=&pageSize=` |
| GET | `/brand/detail/{brandId}` | 品牌详情 |
| GET | `/brand/productList` | 某品牌下的商品 `?brandId=&pageNum=&pageSize=` |

### 登录注册（SSO）

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/sso/login` | 登录 `{ username, password }` → 返回 token |
| POST | `/sso/register` | 注册 `{ username, password, phone, authCode }` |
| GET | `/sso/getAuthCode` | 获取短信验证码 `?phone=` |
| GET | `/sso/info` | 获取当前登录用户信息（需登录） |
| POST | `/sso/logout` | 退出登录 |
| POST | `/sso/updatePassword` | 修改密码 |

### 购物车

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/cart/list` | 购物车列表（需登录） |
| POST | `/cart/add` | 加入购物车 `{ productId, quantity }` |
| GET | `/cart/update/quantity` | 修改数量 `?id=&quantity=` |
| GET | `/cart/getProduct/{productId}` | 获取购物车中某商品信息 |
| POST | `/cart/update/attr` | 修改商品规格 |
| POST | `/cart/delete` | 删除商品 `?ids=1,2,3` |
| POST | `/cart/clear` | 清空购物车 |

### 订单

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/order/generateConfirmOrder` | 生成确认单 |
| POST | `/order/generateOrder` | 提交订单 `{ cartIds }` |
| GET | `/order/list` | 订单列表 `?pageNum=&pageSize=&status=` |
| GET | `/order/detail/{orderId}` | 订单详情 |
| POST | `/order/cancelOrder` | 取消订单 |
| POST | `/order/confirmReceiveOrder` | 确认收货 |
| POST | `/order/deleteOrder` | 删除订单 |
| POST | `/order/paySuccess` | 支付成功回调 |

### 会员

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/member/profile` | 用户画像（需登录） |
| GET | `/member/profile/refresh` | 刷新用户画像 |
| GET | `/member/address/list` | 收货地址列表 |
| POST | `/member/address/add` | 添加收货地址 |
| POST | `/member/address/update/{id}` | 修改收货地址 |
| POST | `/member/address/delete/{id}` | 删除收货地址 |
| GET | `/member/address/{id}` | 获取单个地址 |
| POST | `/member/attention/add` | 关注品牌 |
| POST | `/member/attention/delete` | 取消关注品牌 |
| GET | `/member/attention/list` | 品牌关注列表 |
| POST | `/member/productCollection/add` | 收藏商品 |
| POST | `/member/productCollection/delete` | 取消收藏 |
| GET | `/member/productCollection/list` | 收藏商品列表 |

### 浏览记录

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/member/readHistory/create` | 创建浏览记录 |
| POST | `/member/readHistory/delete` | 删除浏览记录（批量） |
| POST | `/member/readHistory/clear` | 清空浏览记录 |
| GET | `/member/readHistory/list` | 浏览记录列表 |

### 优惠券

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/member/coupon/list` | 可用优惠券列表 |
| GET | `/member/coupon/listHistory` | 优惠券领取记录 |
| POST | `/member/coupon/add/{couponId}` | 领取优惠券 |
| GET | `/member/coupon/list/cart/{type}` | 购物车可用优惠券 |
| GET | `/member/coupon/listByProduct/{productId}` | 商品可用优惠券 |

### 支付宝

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/alipay/pay` | 支付宝支付 |
| GET | `/alipay/webPay` | PC 网页支付 |

### 退货

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/returnApply/create` | 申请退货 |

---

## 认证说明

- 登录后 token 存 localStorage，请求拦截器自动拼 `Authorization: Bearer {token}`
- 网关对 `/mall-portal/sso/**`、`/mall-portal/home/**`、`/mall-portal/product/**`、`/mall-portal/brand/**` 放行
- 其余接口需登录后调用

---

## 项目结构

```
src/
├── views/           Vue 页面
│   ├── Home.vue     首页
│   ├── ProductDetail.vue  商品详情
│   ├── Cart.vue     购物车
│   ├── Login.vue    登录
│   ├── Register.vue 注册
│   └── Orders.vue   我的订单
├── apis/portal.ts   接口层（统一管理所有 API 调用）
├── stores/user.ts   用户状态（Pinia）
├── utils/http.ts    Axios 封装（baseURL + token + 错误拦截）
├── router/index.ts  路由配置
└── styles/global.css 全局样式
```