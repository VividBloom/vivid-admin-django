# Monitoring App

## 1. 功能概述

`monitoring` 应用负责系统的运行状态监控，核心功能包括：

*   **SQL 监控**：记录所有执行的 SQL 语句，并自动标记慢查询，便于性能优化。
*   **Celery 监控**：实时监控 Celery Worker 的在线状态与任务队列的堆积情况。
*   **任务历史**：记录异步任务的执行结果、状态与耗时。

## 2. API 清单

### Celery 监控模块

| 接口名称 | URL | 方法 | 请求格式 | 响应格式 | 权限要求 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Worker 状态 | `/api/monitoring/celery/workers/` | GET | - | JSON | IsAdminUser |
| 队列统计 | `/api/monitoring/celery/queue_stats/` | GET | - | JSON | IsAdminUser |

### 任务结果模块

| 接口名称 | URL | 方法 | 请求格式 | 响应格式 | 权限要求 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 任务列表 | `/api/monitoring/tasks/` | GET | - | JSON | IsAdminUser |
| 任务详情 | `/api/monitoring/tasks/{id}/` | GET | - | JSON | IsAdminUser |

## 3. 使用案例

### 获取 Worker 状态

**请求:**

```bash
curl -X GET http://localhost:8000/api/monitoring/celery/workers/ \
  -H "Authorization: Bearer <admin_token>"
```

**响应:**

```json
{
  "celery@worker1": {
    "status": "online",
    "concurrency": 4,
    "active_tasks": []
  }
}
```

### 查询任务历史

**请求:**

```bash
curl -X GET http://localhost:8000/api/monitoring/tasks/?status=SUCCESS \
  -H "Authorization: Bearer <admin_token>"
```

**响应:**

```json
{
  "count": 100,
  "results": [
    {
      "task_id": "uuid...",
      "task_name": "apps.translation.tasks.translate_text",
      "status": "SUCCESS",
      "result": "Translated text...",
      "date_done": "2023-10-01T12:00:00Z"
    }
  ]
}
```

## 4. 环境依赖

*   Python 3.8+
*   Django 4.2+
*   celery
*   django-celery-results
*   redis (作为消息队列)

## 5. 测试指引

运行单元测试：

```bash
python manage.py test apps.monitoring
```

## 6. 更新日志

| 版本 | 日期 | 说明 |
| :--- | :--- | :--- |
| v1.0.0 | 2023-10-01 | 初始版本，包含 SQL 日志与 Celery 监控 |
