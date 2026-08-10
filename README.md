之恶功能# mall-swarm 微服务商城

Spring Cloud 微服务电商系统，包含后台管理 + 前台商城 + 移动端 + AI 导购。

---

## 项目结构

```
mall-swarm-master/
│
├── mall-swarm-master/         🔧 后端微服务（Spring Cloud）
│   ├── mall-common/               公共模块（工具、配置、异常）
│   ├── mall-mbg/                  MyBatis Generator 生成的 mapper、model
│   ├── mall-admin/                后台管理服务 :8080
│   ├── mall-portal/               前台商城服务 :8085
│   ├── mall-search/               搜索服务 :8081
│   ├── mall-auth/                 认证中心（OAuth2）:8401
│   ├── mall-gateway/              API 网关 :8201
│   ├── mall-monitor/              监控中心（Spring Boot Admin）:8101
│   ├── mall-demo/                 演示服务 :8306
│   ├── mall-agent/                AI 导购 Agent（Python/FastAPI）:8501
│   ├── mall-ai/                   AI 工具调用服务（Spring AI）:8307
│   └── document/                  部署文件、SQL、K8s、ELK 配置
│
├── mall-admin-web/            🖥️ 后台管理前端（Vue3 + Element Plus）
├── mall-app-web-master/       📱 移动端商城（uni-app，支持 H5/小程序/App）
├── mall-portal-web/           🌐 网页端商城（Vue3 + Vite，刚创建）
└── api-test-panel.html        🧪 接口测试面板（浏览器直接打开）
```

---

## 技术栈

| 层级 | 技术 |
|------|------|
| 后端框架 | Spring Boot 3.2、Spring Cloud Gateway、Spring Cloud Alibaba |
| 注册中心 | Nacos |
| 认证鉴权 | Sa-Token + OAuth2 |
| 数据库 | MySQL 5.7 |
| 缓存 | Redis 7 |
| 搜索引擎 | Elasticsearch 7.17 |
| 消息队列 | RabbitMQ 3.9 |
| 日志 | ELK（Elasticsearch + Logstash + Kibana） |
| 文档 | SpringDoc OpenAPI 3 + Knife4j |
| 监控 | Spring Boot Admin |
| 容器化 | Docker + Docker Compose |
| AI 服务 | Python FastAPI + LangGraph |

---

## 快速启动

> 以下命令默认从项目根目录 `mall-swarm-master/` 执行。
>
> ```powershell
> # 假设你的目录结构是：
> # C:\javaa\mall-swarm-master\
> #   ├── mall-swarm-master\    ← 从这里执行（pom.xml 所在目录）
> #   ├── mall-admin-web\
> #   ├── mall-portal-web\
> #   └── mall-app-web-master\
>
> cd C:\javaa\mall-swarm-master\mall-swarm-master
> ```

### 1. 启动基础设施

```bash
docker compose -f document/docker/docker-compose-env.yml up -d
```

启动 MySQL、Redis、Elasticsearch、RabbitMQ、Nacos、MongoDB、Nginx、Logstash、Kibana。

### 2. 导入数据库

```bash
# 创建数据库
docker exec -i mysql mysql -uroot -proot -e "CREATE DATABASE IF NOT EXISTS mall DEFAULT CHARACTER SET utf8mb4"

# 导入 SQL（必须用 docker cp 避免管道中文乱码）
docker cp document/sql/mall.sql mysql:/tmp/mall.sql
docker exec mysql sh -c "mysql -uroot -proot mall < /tmp/mall.sql"
```

### 3. 编译并构建 Docker 镜像

```bash
mvn clean package -DskipTests -pl '!mall-agent,!mall-ai'
```

跳过 mall-agent（Python Docker 构建）和 mall-ai（暂未适配）。

### 4. 启动微服务

```bash
docker compose -f document/docker/docker-compose-app.yml up -d --pull never
```

### 5. 启动前端

```powershell
# 后台管理 (localhost:5173)
cd ..\mall-admin-web; npm install; npm run dev

# 网页商城 (localhost:5180)
cd ..\mall-portal-web; npm install; npm run dev

# 移动端 H5 (localhost:5174)
cd ..\mall-app-web-master\mall-app-web-master; npm install; npm run dev:h5
```

---

## 服务端口一览

| 服务 | 端口 | 说明 |
|------|------|------|
| mall-gateway | 8201 | API 网关（唯一入口） |
| mall-admin | 8080 | 后台管理服务 |
| mall-portal | 8085 | 前台商城服务 |
| mall-search | 8081 | 搜索服务 |
| mall-auth | 8401 | 认证中心（OAuth2） |
| mall-monitor | 8101 | 监控中心 |
| mall-agent | 8501 | AI 导购 Agent（Python） |
| mall-ai | 8307 | AI 工具调用 |
| mall-demo | 8306 | 演示服务 |
| Nacos | 8848 | 注册中心 & 配置中心 |
| MySQL | 3306 | 数据库 |
| Redis | 6379 | 缓存 |
| Elasticsearch | 9200 | 搜索引擎 |
| RabbitMQ | 5672 / 15672 | 消息队列 / 管理后台 |
| Kibana | 5601 | 日志可视化 |
| MongoDB | 27017 | AI 日志存储 |

---

## 接口文档（Swagger）

通过网关统一访问：

| 服务 | Swagger 地址 |
|------|-------------|
| 后台管理 | http://localhost:8201/mall-admin/swagger-ui/index.html |
| 前台商城 | http://localhost:8201/mall-portal/swagger-ui/index.html |
| 搜索服务 | http://localhost:8201/mall-search/swagger-ui/index.html |

---

## 后端服务接口汇总

### mall-admin（后台管理）— `http://localhost:8201/mall-admin`

**商品管理**

| 路径前缀 | 功能 |
|---------|------|
| `/brand` | 品牌 CRUD、分页列表 |
| `/product` | 商品 CRUD、上架/下架、分页搜索 |
| `/productCategory` | 商品分类 CRUD、树形结构 |
| `/productAttribute` | 商品属性 CRUD |
| `/productAttribute/category` | 属性分类 |
| `/sku` | SKU 库存管理 |

**订单管理**

| 路径前缀 | 功能 |
|---------|------|
| `/order` | 订单列表、发货、关闭、删除 |
| `/returnApply` | 退货申请审核 |
| `/returnReason` | 退货原因配置 |
| `/orderSetting` | 订单设置（超时、自动确认） |
| `/companyAddress` | 发货地址管理 |

**营销管理**

| 路径前缀 | 功能 |
|---------|------|
| `/coupon` | 优惠券 CRUD、发放 |
| `/couponHistory` | 优惠券领取记录 |
| `/flash` | 秒杀活动 CRUD |
| `/flashSession` | 秒杀场次配置 |
| `/flashProductRelation` | 秒杀商品关联 |
| `/home/advertise` | 首页轮播广告 |
| `/home/brand` | 首页品牌推荐 |
| `/home/newProduct` | 首页新品推荐 |
| `/home/recommendProduct` | 首页人气推荐 |
| `/home/recommendSubject` | 首页专题推荐 |

**内容管理**

| 路径前缀 | 功能 |
|---------|------|
| `/subject` | 专题管理 |
| `/prefrenceArea` | 优选专区 |

**用户权限**

| 路径前缀 | 功能 |
|---------|------|
| `/admin` | 用户 CRUD、登录、注册 |
| `/role` | 角色 CRUD、分配菜单/资源 |
| `/menu` | 菜单树 CRUD |
| `/resource` | 资源 CRUD |
| `/resourceCategory` | 资源分类 |
| `/memberLevel` | 会员等级配置 |

**文件上传**

| 路径前缀 | 功能 |
|---------|------|
| `/minio/upload` | MinIO 文件上传 |
| `/aliyun/oss/upload` | 阿里云 OSS 上传 |

### mall-portal（前台商城）— `http://localhost:8201/mall-portal`

**首页**

| 路径 | 说明 |
|------|------|
| `GET /home/content` | 首页内容（Banner + 推荐） |
| `GET /home/recommendProductList` | 首页推荐商品 |
| `GET /home/hotProductList` | 热销商品 TOP N |
| `GET /home/newProductList` | 新品推荐 |
| `GET /home/subjectList` | 专题列表 |
| `GET /home/productCateList/{parentId}` | 首页分类 |

**商品**

| 路径 | 说明 |
|------|------|
| `GET /product/search` | 搜索商品（分页 + 筛选） |
| `GET /product/detail/{id}` | 商品详情 |
| `GET /product/categoryTreeList` | 全部分类（树形） |

**品牌**

| 路径 | 说明 |
|------|------|
| `GET /brand/recommendList` | 推荐品牌 |
| `GET /brand/detail/{brandId}` | 品牌详情 |
| `GET /brand/productList` | 品牌商品列表 |

**登录**

| 路径 | 说明 |
|------|------|
| `POST /sso/login` | 登录 → 返回 token |
| `POST /sso/register` | 注册 |
| `GET /sso/getAuthCode` | 获取验证码 |
| `GET /sso/info` | 用户信息 |
| `POST /sso/logout` | 退出 |

**购物车**

| 路径 | 说明 |
|------|------|
| `GET /cart/list` | 购物车列表 |
| `POST /cart/add` | 加入购物车 |
| `GET /cart/update/quantity` | 修改数量 |
| `POST /cart/delete` | 删除 `?ids=1,2,3` |

**订单**

| 路径 | 说明 |
|------|------|
| `POST /order/generateOrder` | 提交订单 |
| `GET /order/list` | 订单列表 |
| `GET /order/detail/{orderId}` | 订单详情 |
| `POST /order/cancelOrder` | 取消订单 |
| `POST /order/confirmReceiveOrder` | 确认收货 |
| `POST /order/deleteOrder` | 删除订单 |

**会员**

| 路径 | 说明 |
|------|------|
| `GET /member/profile` | 用户画像 |
| `GET /member/address/list` | 收货地址 |
| `POST /member/attention/add` | 关注品牌 |
| `POST /member/productCollection/add` | 收藏商品 |
| `GET /member/readHistory/list` | 浏览记录 |

**优惠券**

| 路径 | 说明 |
|------|------|
| `GET /member/coupon/list` | 可用优惠券 |
| `POST /member/coupon/add/{couponId}` | 领取优惠券 |

**支付**

| 路径 | 说明 |
|------|------|
| `GET /alipay/pay` | 支付宝支付 |
| `GET /alipay/webPay` | PC 网页支付 |

**退货**

| 路径 | 说明 |
|------|------|
| `POST /returnApply/create` | 申请退货 |

### mall-search（搜索服务）— `http://localhost:8201/mall-search`

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/esProduct/search/simple` | 简单搜索 `?keyword=&pageNum=&pageSize=` |
| GET | `/esProduct/search` | 综合搜索（关键词+筛选+排序+分页） |
| GET | `/esProduct/recommend/{id}` | 相关商品推荐 |
| POST | `/esProduct/importAll` | 全量导入商品到 ES |
| GET | `/esProduct/delete/{id}` | 删除 ES 中的商品 |
| GET | `/agent/search` | AI Agent 智能搜索 |

### mall-auth（认证中心）— `http://localhost:8201/mall-auth`

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/oauth2/token` | OAuth2 获取 token（密码模式/客户端模式/授权码） |
| POST | `/oauth2/refresh` | 刷新 token |
| GET | `/oauth2/authorize` | 授权码获取 |
| GET | `/oauth2/check_token` | 校验 token |
| POST | `/rsa/publicKey` | 获取 RSA 公钥 |

---

## 认证流程

```
1. 获取 Token
   后台: POST /mall-admin/admin/login { username, password }
   前台: POST /mall-portal/sso/login { username, password }
   OAuth2: POST /mall-auth/oauth2/token { grant_type, client_id, username, password }

2. 请求头携带
   Authorization: Bearer <token>

3. 网关白名单（无需登录）
   POST   /mall-admin/admin/login
   POST   /mall-admin/admin/register
   POST   /mall-portal/sso/login
   POST   /mall-portal/sso/register
   GET    /mall-portal/home/**
   GET    /mall-portal/product/**
   GET    /mall-portal/brand/**
   /mall-auth/**
   /mall-search/**
```

---

## 用户注册（验证码）

### 模式切换

在 `mall-portal/src/main/resources/application.yml` 中：

```yaml
auth-code:
  mode: dev    # dev=直接返回验证码, sms=发送短信
```

| 模式 | 行为 | 适用场景 |
|------|------|---------|
| `dev` | `/sso/getAuthCode` 把验证码**直接返回**在响应里 | 本地开发、测试 |
| `sms` | `/sso/getAuthCode` 调用短信 API **发送**验证码，不返回 | 生产环境 |

### 开发模式（dev）

```bash
# 1. 获取验证码（直接从响应拿到）
curl "http://localhost:8201/mall-portal/sso/getAuthCode?telephone=13800138000"
# → {"code":200,"data":"417397"}

# 2. 注册
curl -X POST "http://localhost:8201/mall-portal/sso/register" \
  -d "username=新用户名" \
  -d "password=密码" \
  -d "telephone=13800138000" \
  -d "authCode=417397"
# → {"code":200,"message":"注册成功"}
```

> ⚠️ dev 模式下**任何人**都能通过 API 拿到验证码，仅限内网开发使用。

### 短信模式（sms）

**实现方式**：阿里云短信服务 API

1. **开通服务**：[阿里云短信服务控制台](https://dysms.console.aliyun.com/)
   - 申请签名（如"Mall商城"）
   - 申请模板（如"您的验证码为${code}"）→ 拿到模板CODE

2. **添加依赖** (`mall-portal/pom.xml`)：
   ```xml
   <dependency>
       <groupId>com.aliyun</groupId>
       <artifactId>aliyun-java-sdk-dysmsapi</artifactId>
       <version>2.0.24</version>
   </dependency>
   ```

3. **配置文件** (`application.yml`)：
   ```yaml
   auth-code:
     mode: sms
   aliyun:
     sms:
       accessKeyId: your-access-key-id
       accessKeySecret: your-access-key-secret
       signName: Mall商城          # 短信签名
       templateCode: SMS_123456789 # 短信模板CODE
   ```

4. **开启 `sendSms` 方法**：去掉 `UmsMemberServiceImpl.java` 中 `sendSms` 方法的注释，取消 SDK 调用代码。

5. **流程**：
   ```
   用户输入手机号 → 点击"获取验证码"
   → POST /sso/getAuthCode?telephone=138xxxx
   → 阿里云发送短信到用户手机
   → 用户输入验证码 → POST /sso/register
   ```

---

## 常用命令

```bash
# 查看服务状态
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}" | grep mall

# 查看服务日志
docker logs -f mall-gateway    # 网关路由日志
docker logs -f mall-admin      # 后台服务 + SQL
docker logs -f mall-portal     # 前台服务 + SQL
docker logs -f mall-search     # 搜索服务

# 重启单个服务
docker compose -f mall-swarm-master/document/docker/docker-compose-app.yml up -d --force-recreate mall-admin

# 停止所有服务
docker compose -f mall-swarm-master/document/docker/docker-compose-app.yml down
```
