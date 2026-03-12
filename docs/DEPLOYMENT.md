
# 部署指南

本文档提供 Vivid Admin 项目的生产环境部署步骤。

## 1. 环境准备

- **操作系统**: Ubuntu 22.04 LTS (推荐) 或 CentOS 7+
- **Python**: 3.10+
- **Database**: PostgreSQL 14+
- **Cache**: Redis 6+
- **Web Server**: Nginx
- **Process Manager**: Supervisor 或 Systemd

## 2. 代码获取与依赖安装

```bash
# 克隆代码
git clone https://github.com/your-repo/vivid-admin.git
cd vivid-admin

# 创建虚拟环境
python3 -m venv .venv
source .venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

## 3. 配置环境变量

复制示例配置并修改：

```bash
cp .env.example .env
vim .env
```

**关键配置项修改**:
- `DJANGO_SECRET_KEY`: 生成强随机字符串 (可使用 `openssl rand -base64 32`)
- `DJANGO_DEBUG`: 设置为 `False`
- `DJANGO_ALLOWED_HOSTS`: 设置为您的域名或 IP (如 `api.example.com`)
- `DATABASE_URL`: 设置生产数据库连接
- `REDIS_URL`: 设置生产 Redis 连接

## 4. 数据库迁移与静态资源

```bash
# 执行数据库迁移
python manage.py migrate

# 收集静态文件
python manage.py collectstatic --noinput

# 创建超级管理员
python manage.py createsuperuser
```

## 5. 应用服务配置 (Gunicorn)

创建 `gunicorn_config.py`:

```python
bind = "127.0.0.1:8000"
workers = 3
accesslog = "/var/log/vivid_admin/access.log"
errorlog = "/var/log/vivid_admin/error.log"
capture_output = True
loglevel = "info"
```

启动命令测试:
```bash
gunicorn -c gunicorn_config.py config.wsgi:application
```

## 6. 进程管理 (Supervisor)

创建 `/etc/supervisor/conf.d/vivid_admin.conf`:

```ini
[program:vivid_admin]
directory=/path/to/vivid_admin
command=/path/to/vivid_admin/.venv/bin/gunicorn -c gunicorn_config.py config.wsgi:application
user=www-data
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/vivid_admin/gunicorn.log
environment=DJANGO_SETTINGS_MODULE="config.settings.prod"
```

## 7. Web 服务器配置 (Nginx)

创建 `/etc/nginx/sites-available/vivid_admin`:

```nginx
server {
    listen 80;
    server_name api.example.com;

    location /static/ {
        alias /path/to/vivid_admin/staticfiles/;
    }

    location /media/ {
        alias /path/to/vivid_admin/media/;
    }

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

启用站点并重启 Nginx:
```bash
ln -s /etc/nginx/sites-available/vivid_admin /etc/nginx/sites-enabled/
nginx -t
systemctl restart nginx
```

## 8. 快捷管理脚本

项目根目录提供了 PowerShell 脚本 (Windows) 和 Shell 脚本 (Linux) 用于快速切换环境：

- **Windows**:
  - `.\manage_dev.ps1`: 开发环境
  - `.\manage_prod.ps1`: 生产环境
  - `.\manage_test.ps1`: 测试环境

- **Linux**:
  - `export DJANGO_SETTINGS_MODULE=config.settings.prod`

## 9. Docker 容器化部署

项目已提供 `Dockerfile` 与 `docker-compose.yml`，包含以下服务：

- `web`: Django + Gunicorn（通过 Supervisor 启动）
- `worker`: Celery Worker（处理异步任务：Whisper / Translation / Unwatermark）
- `postgres`: PostgreSQL
- `redis`: Redis（消息队列 / 缓存 / Constance 后端）
- `nginx`: 反向代理 + 静态与媒体文件服务

启动方式：

```bash
docker-compose up -d --build
```

常用命令：

```bash
docker-compose logs -f web
docker-compose logs -f worker
docker-compose exec web python manage.py migrate
docker-compose exec web python manage.py createsuperuser
```

接口文档：

- Swagger UI: `http://<host>/api/docs/`
- OpenAPI Schema: `http://<host>/api/schema/`
