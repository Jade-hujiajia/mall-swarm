@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

REM ============================================================
REM mall-swarm 一键 Docker 部署脚本 (Windows CMD 版)
REM 可以直接双击运行，或在 IntelliJ Terminal (CMD) 中运行
REM ============================================================

set SCRIPT_DIR=%~dp0
set DOCKER_DIR=%SCRIPT_DIR%document\docker
set SQL_FILE=%SCRIPT_DIR%document\sql\mall.sql
set ENV_COMPOSE=%DOCKER_DIR%\docker-compose-env.yml
set APP_COMPOSE=%DOCKER_DIR%\docker-compose-app.yml

echo.
echo ╔══════════════════════════════════════════════════════╗
echo ║       mall-swarm 一键 Docker 部署脚本               ║
echo ╚══════════════════════════════════════════════════════╝
echo.

REM ---------- 前置检查 ----------
echo [INFO] 检查运行环境...

docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERR] 未找到 Docker，请先安装 Docker Desktop
    pause
    exit /b 1
)
echo [OK]   Docker 已安装

docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERR] Docker 未运行，请先启动 Docker Desktop
    pause
    exit /b 1
)
echo [OK]   Docker 正在运行

echo.

REM ====================================================================
REM 阶段 1：启动基础设施
REM ====================================================================
echo [INFO] =================================================================
echo [INFO] 阶段 1/4：启动基础设施服务
echo [INFO] =================================================================

cd /d "%DOCKER_DIR%"

echo [INFO] 拉取镜像 ^& 启动容器...
docker compose -f "%ENV_COMPOSE%" up -d

echo [OK]   基础设施启动完成！

REM ---------- 等待 MySQL 就绪 ----------
echo [INFO] 等待 MySQL 就绪...
for /l %%i in (1,1,30) do (
    docker exec mysql mysqladmin ping -uroot -proot --silent >nul 2>&1
    if !errorlevel! equ 0 goto :mysql_ready
    <nul set /p =.
    timeout /t 2 >nul
)
echo.
echo [ERR] MySQL 启动超时，请手动检查
pause
exit /b 1

:mysql_ready
echo.
echo [OK]   MySQL 已就绪

REM ====================================================================
REM 阶段 2：导入数据库
REM ====================================================================
echo [INFO] =================================================================
echo [INFO] 阶段 2/4：导入数据库
echo [INFO] =================================================================

if exist "%SQL_FILE%" (
    echo [INFO] 创建数据库...
    docker exec -i mysql mysql -uroot -proot -e "CREATE DATABASE IF NOT EXISTS mall DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;" 2>nul
    echo [INFO] 导入 %SQL_FILE% ...
    type "%SQL_FILE%" | docker exec -i mysql mysql -uroot -proot mall
    echo [OK]   数据库导入完成
) else (
    echo [WARN] 未找到 SQL 文件，跳过导入
)

echo.

REM ====================================================================
REM 阶段 3：构建应用镜像
REM ====================================================================
echo [INFO] =================================================================
echo [INFO] 阶段 3/4：构建应用 Docker 镜像
echo [INFO] =================================================================

cd /d "%SCRIPT_DIR%"
echo [INFO] 执行 mvn clean package -DskipTests ...
call mvn clean package -DskipTests

if %errorlevel% neq 0 (
    echo [ERR] Maven 构建失败，请检查错误信息
    pause
    exit /b 1
)
echo [OK]   应用镜像构建完成

REM ====================================================================
REM 阶段 4：启动应用服务
REM ====================================================================
echo [INFO] =================================================================
echo [INFO] 阶段 4/4：启动应用微服务
echo [INFO] =================================================================

cd /d "%DOCKER_DIR%"
docker compose -f "%APP_COMPOSE%" up -d

echo [OK]   应用服务启动完成

REM ====================================================================
REM 完成信息
REM ====================================================================
echo.
echo ╔══════════════════════════════════════════════════════╗
echo ║              部署完成！                             ║
echo ╚══════════════════════════════════════════════════════╝
echo.
echo   服务访问地址：
echo   Nacos 注册中心      http://localhost:8848/nacos
echo   监控中心            http://localhost:8101  (账号: macro / 密码: 123456)
echo   API 网关            http://localhost:8201
echo   后台管理 Swagger    http://localhost:8201/mall-admin/swagger-ui.html
echo   前台商城 Swagger    http://localhost:8201/mall-portal/swagger-ui.html
echo   搜索服务 Swagger    http://localhost:8201/mall-search/swagger-ui.html
echo   Kibana (日志)       http://localhost:5601
echo   RabbitMQ 管理       http://localhost:15672
echo.
echo   常用命令：
echo   查看所有容器        docker ps
echo   查看应用日志        docker logs -f mall-admin
echo   停止所有服务        docker compose -f %ENV_COMPOSE% -f %APP_COMPOSE% down
echo.
pause
