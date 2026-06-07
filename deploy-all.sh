#!/usr/bin/env bash
# ============================================================
# mall-swarm 一键 Docker 部署脚本
# 用法: ./deploy-all.sh [选项]
# 选项:
#   --skip-build    跳过 Maven 构建（镜像已存在时使用）
#   --skip-sql      跳过数据库导入（数据库已初始化时使用）
#   --env-only      仅启动基础设施（MySQL/Redis/ES 等）
#   --app-only      仅启动应用服务（前提：环境已运行 & 镜像已构建）
# ============================================================

set -e

# ---------- 自动检测 docker compose 命令 ----------
if command -v docker-compose &> /dev/null; then
    DOCKER_COMPOSE="docker-compose"
elif docker compose version &> /dev/null; then
    DOCKER_COMPOSE="docker compose"
else
    echo "[ERR] 未找到 docker-compose 或 docker compose"
    exit 1
fi

# ---------- 路径配置 ----------
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
DOCKER_DIR="${SCRIPT_DIR}/document/docker"
SQL_FILE="${SCRIPT_DIR}/document/sql/mall.sql"
ENV_COMPOSE="${DOCKER_DIR}/docker-compose-env.yml"
APP_COMPOSE="${DOCKER_DIR}/docker-compose-app.yml"

# ---------- 颜色输出 ----------
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

info()  { echo -e "${CYAN}[INFO]${NC}  $*"; }
ok()    { echo -e "${GREEN}[OK]${NC}    $*"; }
warn()  { echo -e "${YELLOW}[WARN]${NC}  $*"; }
err()   { echo -e "${RED}[ERR]${NC}   $*"; }

# ---------- 参数解析 ----------
SKIP_BUILD=false
SKIP_SQL=false
ENV_ONLY=false
APP_ONLY=false

for arg in "$@"; do
    case $arg in
        --skip-build) SKIP_BUILD=true ;;
        --skip-sql)   SKIP_SQL=true ;;
        --env-only)   ENV_ONLY=true ;;
        --app-only)   APP_ONLY=true ;;
        *) err "未知参数: $arg"; exit 1 ;;
    esac
done

echo ""
echo -e "${CYAN}╔══════════════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║       mall-swarm 一键 Docker 部署脚本               ║${NC}"
echo -e "${CYAN}╚══════════════════════════════════════════════════════╝${NC}"
echo ""

# ---------- 前置检查 ----------
info "检查运行环境..."

if ! command -v docker &> /dev/null; then
    err "未找到 Docker，请先安装 Docker Desktop"
    exit 1
fi
ok "Docker 已安装"

# docker compose 检测已在脚本开头完成，这里直接确认
ok "docker compose 可用"

# 检查 Docker 是否正在运行
if ! docker info &> /dev/null; then
    err "Docker 未运行，请先启动 Docker Desktop"
    exit 1
fi
ok "Docker 正在运行"

if [ "$APP_ONLY" = false ] && [ "$SKIP_BUILD" = false ]; then
    if ! command -v mvn &> /dev/null && [ ! -f ./mvnw ]; then
        err "未找到 Maven，请安装 Maven 或使用 --skip-build 跳过构建"
        exit 1
    fi
    ok "Maven 已就绪"
fi

echo ""

# ====================================================================
# 阶段 1：启动基础设施
# ====================================================================
if [ "$APP_ONLY" = false ]; then
    info "================================================================="
    info "阶段 1/4：启动基础设施服务"
    info "================================================================="

    cd "$DOCKER_DIR"

    # 先检查是否已有运行的容器
    RUNNING_COUNT=$(docker ps -q --filter "compose=1" 2>/dev/null | wc -l || echo 0)
    if [ "$RUNNING_COUNT" -gt 0 ]; then
        warn "检测到已有运行中的容器，尝试重新启动..."
        ${DOCKER_COMPOSE} -f "$ENV_COMPOSE" down 2>/dev/null || true
    fi

    info "拉取镜像 & 启动容器..."
    ${DOCKER_COMPOSE} -f "$ENV_COMPOSE" up -d

    ok "基础设施启动完成！"

    # ---------- 等待 MySQL 就绪 ----------
    info "等待 MySQL 就绪..."
    RETRIES=30
    until docker exec mysql mysqladmin ping -uroot -proot --silent 2>/dev/null; do
        ((RETRIES--))
        if [ $RETRIES -le 0 ]; then
            err "MySQL 启动超时，请手动检查"
            exit 1
        fi
        echo -n "."
        sleep 2
    done
    echo ""
    ok "MySQL 已就绪"

    # ====================================================================
    # 阶段 2：导入数据库
    # ====================================================================
    if [ "$SKIP_SQL" = false ]; then
        info "================================================================="
        info "阶段 2/4：导入数据库"
        info "================================================================="

        if [ -f "$SQL_FILE" ]; then
            info "导入 ${SQL_FILE} ..."
            # 先创建数据库（如果不存在）
            docker exec -i mysql mysql -uroot -proot -e "CREATE DATABASE IF NOT EXISTS mall DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;" 2>/dev/null
            docker exec -i mysql mysql -uroot -proot mall < "$SQL_FILE"
            ok "数据库导入完成"
        else
            warn "未找到 SQL 文件: ${SQL_FILE}，跳过导入"
        fi
    else
        info "--skip-sql 已指定，跳过数据库导入"
    fi
fi

# ====================================================================
# 阶段 3：构建应用镜像
# ====================================================================
if [ "$ENV_ONLY" = false ] && [ "$SKIP_BUILD" = false ]; then
    info "================================================================="
    info "阶段 3/4：构建应用 Docker 镜像"
    info "================================================================="

    cd "$SCRIPT_DIR"
    info "执行 mvn clean package -DskipTests ..."
    mvn clean package -DskipTests

    ok "应用镜像构建完成"
elif [ "$ENV_ONLY" = false ]; then
    info "--skip-build 已指定，跳过 Maven 构建"
fi

# ====================================================================
# 阶段 4：启动应用服务
# ====================================================================
if [ "$ENV_ONLY" = false ]; then
    info "================================================================="
    info "阶段 4/4：启动应用微服务"
    info "================================================================="

    cd "$DOCKER_DIR"
    ${DOCKER_COMPOSE} -f "$APP_COMPOSE" up -d

    ok "应用服务启动完成"
fi

# ====================================================================
# 完成信息
# ====================================================================
echo ""
echo -e "${GREEN}╔══════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║              部署完成！                             ║${NC}"
echo -e "${GREEN}╚══════════════════════════════════════════════════════╝${NC}"
echo ""
echo -e "  服务访问地址："
echo -e "  ${CYAN}Nacos 注册中心${NC}     http://localhost:8848/nacos"
echo -e "  ${CYAN}监控中心${NC}           http://localhost:8101  (账号: macro / 密码: 123456)"
echo -e "  ${CYAN}API 网关${NC}           http://localhost:8201"
echo -e "  ${CYAN}后台管理 Swagger${NC}   http://localhost:8201/mall-admin/swagger-ui.html"
echo -e "  ${CYAN}前台商城 Swagger${NC}   http://localhost:8201/mall-portal/swagger-ui.html"
echo -e "  ${CYAN}搜索服务 Swagger${NC}   http://localhost:8201/mall-search/swagger-ui.html"
echo -e "  ${CYAN}Kibana (日志)${NC}      http://localhost:5601"
echo -e "  ${CYAN}RabbitMQ 管理${NC}     http://localhost:15672"
echo ""
echo -e "  常用命令："
echo -e "  ${YELLOW}查看所有容器${NC}      docker ps"
echo -e "  ${YELLOW}查看应用日志${NC}      docker logs -f mall-admin"
echo -e "  ${YELLOW}停止所有服务${NC}      cd ${DOCKER_DIR} && ${DOCKER_COMPOSE} -f docker-compose-env.yml -f docker-compose-app.yml down"
echo ""
