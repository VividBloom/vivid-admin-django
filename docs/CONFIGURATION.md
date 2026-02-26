
# 配置管理与环境切换指南

Vivid Admin 项目采用 **django-patterns** 的标准配置管理方案，完全通过环境变量控制运行环境。

## 1. 配置文件结构

项目配置位于 `config/settings/` 目录，采用分层结构：

```
config/settings/
├── base.py              # 基础配置 (聚合所有组件)
├── development.py       # 开发环境配置 (DEBUG=True)
├── production.py        # 生产环境配置 (DEBUG=False, 安全增强)
├── testing.py           # 测试环境配置 (内存数据库/缓存)
├── env.py               # 环境变量加载器
└── components/          # 模块化配置组件
```

## 2. 环境变量文件 (.env)

项目根目录下支持以下环境变量文件，系统会根据环境自动加载：

- `.env.dev`: 开发环境配置
- `.env.prod`: 生产环境配置
- `.env.test`: 测试环境配置
- `.env`: 默认配置 (当未指定环境时使用)

请参考 `.env.example` 创建您需要的环境文件。

## 3. 如何切换环境

不再使用特定的脚本文件，而是通过设置 `DJANGO_SETTINGS_MODULE` 或 `DJANGO_ENV` 环境变量来控制。

### 3.1 本地开发 (Development)

**Windows (PowerShell):**
```powershell
# 方式一: 设置环境变量 (推荐)
$env:DJANGO_SETTINGS_MODULE = "config.settings.development"
python manage.py runserver

# 方式二: 命令行参数
python manage.py runserver --settings=config.settings.development
```

**Linux / Mac:**
```bash
export DJANGO_SETTINGS_MODULE=config.settings.development
python manage.py runserver
```

### 3.2 生产环境 (Production)

**Windows (PowerShell):**
```powershell
$env:DJANGO_SETTINGS_MODULE = "config.settings.production"
python manage.py check --deploy
```

**Linux / Mac:**
```bash
export DJANGO_SETTINGS_MODULE=config.settings.production
python manage.py check --deploy
```

### 3.3 测试环境 (Testing)

**Windows (PowerShell):**
```powershell
$env:DJANGO_SETTINGS_MODULE = "config.settings.testing"
python manage.py test
```

**Linux / Mac:**
```bash
export DJANGO_SETTINGS_MODULE=config.settings.testing
python manage.py test
```

## 4. 环境变量优先级

配置加载遵循以下优先级（由高到低）：

1. **系统环境变量**: `os.environ` 中的值
2. **环境文件**: `.env.prod` / `.env.dev` / `.env.test` (根据 `DJANGO_SETTINGS_MODULE` 自动选择)
3. **默认文件**: `.env`
4. **代码默认值**: Python 代码中定义的 `default` 值

## 5. CI/CD 流水线示例

在 CI/CD 环境中，通常直接注入环境变量而非使用 `.env` 文件。

### GitHub Actions 示例

```yaml
name: Django CI

on: [push, pull_request]

jobs:
  build:
    runs-on: ubuntu-latest
    env:
      DJANGO_SETTINGS_MODULE: config.settings.testing
      DJANGO_SECRET_KEY: 'test-secret-key'
      DATABASE_URL: 'sqlite:///db.sqlite3'
      REDIS_URL: 'redis://localhost:6379/0'
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.10'
        
    - name: Install Dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
        
    - name: Run Tests
      run: |
        python manage.py test
```
