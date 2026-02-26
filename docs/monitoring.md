# Monitoring Module (监控模块)

## 1. 应用概述 (Overview)
Monitoring 模块提供了对后台异步任务系统 (Celery) 的实时监控和历史记录查询功能。它帮助运维人员和开发者了解 Worker 的健康状态、队列积压情况以及任务执行结果。

### 核心功能 (Features)
- **Worker 监控**: 实时查看所有 Celery Worker 的在线状态、并发数及正在执行的任务。
- **队列统计**: 统计各队列中的任务积压情况 (Active/Reserved/Scheduled)。
- **任务历史**: 基于 `django-celery-results`，提供持久化的任务执行历史记录查询。
- **故障排查**: 快速定位失败任务及其异常堆栈信息。

## 2. 技术栈与架构 (Tech Stack & Architecture)

### 技术栈
- **框架**: Django REST Framework
- **监控源**: Celery Inspect API
- **持久化**: Django Celery Results (Database Backend)

### 架构说明
该模块通过 Celery 的 Control/Inspect API 直接与 Broker (Redis) 通信，获取运行时状态；同时通过读取数据库中的 `TaskResult` 表获取历史数据。

## 3. 安装与配置 (Installation)

### 前置要求
- Celery Worker 正在运行
- `django-celery-results` 已安装并配置

### 配置步骤
1.  **添加应用**:
    在 `settings.py` 中确保已添加：
    ```python
    INSTALLED_APPS = [
        ...,
        'django_celery_results',
        'apps.monitoring',
    ]
    ```

2.  **配置 Celery Result Backend**:
    ```python
    CELERY_RESULT_BACKEND = 'django-db'
    ```

3.  **运行迁移**:
    ```bash
    python manage.py migrate django_celery_results
    ```

## 4. API 接口说明 (API Reference)

### 4.1 获取 Worker 状态 (Get Worker Status)
- **URL**: `/api/monitoring/celery/workers/`
- **Method**: `GET`
- **Auth**: Bearer Token

#### 响应示例
```json
{
    "celery@worker1": {
        "active_tasks": 1,
        "reserved_tasks": 0,
        "scheduled_tasks": 0,
        "stats": {
            "pool": "prefork",
            "concurrency": 4
        }
    }
}
```

### 4.2 获取队列统计 (Get Queue Stats)
- **URL**: `/api/monitoring/celery/queue_stats/`
- **Method**: `GET`

#### 响应示例
```json
{
    "total_active": 5,
    "total_reserved": 2,
    "details": { ... }
}
```

### 4.3 查询任务历史 (Task History)
- **URL**: `/api/monitoring/tasks/`
- **Method**: `GET`
- **Params**: `page`, `page_size`, `status`

#### 响应示例
```json
{
    "count": 100,
    "results": [
        {
            "task_id": "uuid",
            "status": "SUCCESS",
            "result": "...",
            "date_done": "2024-01-01T12:00:00Z"
        }
    ]
}
```

## 5. 典型使用场景 (Usage Scenarios)

### 场景一：监控系统健康度
编写脚本每分钟检查 Worker 状态，如果活跃 Worker 数为 0 则报警。

```python
import requests

url = "http://localhost:8000/api/monitoring/celery/workers/"
headers = {"Authorization": "Bearer YOUR_TOKEN"}

try:
    res = requests.get(url, headers=headers)
    if res.status_code == 200:
        data = res.json()
        if not data:
            print("ALERT: No active workers found!")
        else:
            print(f"Active workers: {list(data.keys())}")
except Exception as e:
    print(f"Monitoring failed: {e}")
```

## 6. 贡献指南 (Contribution)
- 欢迎增加对 RabbitMQ 特定指标的监控支持。
- 建议增加 Prometheus 导出格式支持。

## 7. 更新日志 (Changelog)
- **v1.0**: 初始版本，支持 Celery Worker 状态查看和任务历史查询。
