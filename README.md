# Vivid Admin - 企业级后台管理系统

基于 Django 6 + DRF + Vue(可选) 的现代化企业级后台管理系统后端。

## 项目特点

- **最新技术栈**: 使用 Django 6.x 和 Django REST Framework 3.14+
- **企业级架构**: 模块化设计 (apps 目录结构)，支持微服务拆分
- **高性能**: 
  - 数据库读写分离
  - Redis 缓存支持
  - 慢查询日志监控
  - Docker 容器化部署 + Gunicorn/Gevent
- **安全可靠**: 
  - JWT 认证 (SimpleJWT)
  - RBAC 权限控制 (Django Guardian)
  - 操作日志审计
  - 敏感数据加密 (.env 管理)
- **开发规范**: 
  - 完整的 API 文档 (Swagger/Redoc)
  - 统一的响应格式和异常处理
  - 单元测试覆盖
  - 代码规范 (PEP 8)

## 快速开始

### 1. 环境准备

- Python 3.10+
- PostgreSQL 14+
- Redis 6+

### 2. 安装依赖

```bash
# 创建虚拟环境
python -m venv .venv

# 激活虚拟环境 (Windows)
.venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

### 3. 配置环境变量

复制 `.env.example` 为 `.env`，并修改数据库等配置：

```ini
DJANGO_DEBUG=True
DATABASE_URL=postgres://user:password@localhost:5432/vivid_admin
REDIS_URL=redis://localhost:6379/1
```

### 4. 数据库初始化

```bash
# 生成迁移文件
python manage.py makemigrations

# 执行迁移
python manage.py migrate

# 创建超级用户
python manage.py createsuperuser
```

### 5. 启动开发服务器

```bash
python manage.py runserver
```

访问 http://127.0.0.1:8000 即可看到欢迎页面。
API 文档位于 http://127.0.0.1:8000/api/docs/

## Docker 部署

```bash
# 构建并启动容器
docker-compose up -d --build

# 查看日志
docker-compose logs -f
```

## 目录结构

```
vivid-admin/
├── apps/                   # 业务应用模块
│   ├── common/             # 通用模块 (中间件, 异常处理)
│   ├── content/            # 内容管理 (文章, 分类, 文件)
│   ├── system/             # 系统管理 (配置, 日志, 字典)
│   └── users/              # 用户管理 (用户, 角色, 权限)
├── config/                 # 项目配置
│   ├── settings/           # 分环境配置 (base, development, production, testing)
│   ├── urls.py             # 根路由
```

## SQL 监控

本项目集成了 SQL 日志记录和慢查询监控功能：

- **SQL 日志**: 在开发环境 (`.env.dev`) 中设置 `DJANGO_LOG_SQL=True` 可在控制台输出所有 SQL 语句。
- **慢查询监控**: 自动记录执行时间超过阈值的 SQL 语句（默认 0.5秒）。
  - 配置阈值: `SQL_LOG_THRESHOLD=0.5` (单位：秒)
  - 日志级别: WARNING
