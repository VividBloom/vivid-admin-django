# System App

## 1. 功能概述

`system` 应用负责系统的基础配置与运维管理，核心功能包括：

*   **系统配置**：管理全局的键值对配置，支持动态调整系统行为。
*   **数据字典**：管理系统通用的枚举值与选项列表，支持多级字典。
*   **操作日志**：全量记录用户的敏感操作行为（模块、动作、IP、UA、耗时）。
*   **仪表盘**：提供系统核心指标的实时统计与趋势图表数据。

## 2. API 清单

### 配置模块

| 接口名称 | URL | 方法 | 请求格式 | 响应格式 | 权限要求 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 配置列表 | `/api/system/configs/` | GET | - | JSON | IsAdminUser |
| 更新配置 | `/api/system/configs/{id}/` | PUT/PATCH | JSON | JSON | IsAdminUser |

### 字典模块

| 接口名称 | URL | 方法 | 请求格式 | 响应格式 | 权限要求 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 字典列表 | `/api/system/dicts/` | GET | - | JSON | IsAuthenticated |
| 字典项列表 | `/api/system/dict-items/` | GET | - | JSON | IsAuthenticated |

### 日志模块

| 接口名称 | URL | 方法 | 请求格式 | 响应格式 | 权限要求 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 日志列表 | `/api/system/logs/` | GET | - | JSON | IsAdminUser |

### 仪表盘模块

| 接口名称 | URL | 方法 | 请求格式 | 响应格式 | 权限要求 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 核心统计 | `/api/system/dashboard/stats/` | GET | - | JSON | IsAuthenticated |
| 图表数据 | `/api/system/dashboard/chart_data/` | GET | - | JSON | IsAuthenticated |

## 3. 使用案例

### 获取仪表盘统计

**请求:**

```bash
curl -X GET http://localhost:8000/api/system/dashboard/stats/ \
  -H "Authorization: Bearer <token>"
```

**响应:**

```json
{
  "user_count": 100,
  "article_count": 50,
  "log_count": 200,
  "recent_logs": [...]
}
```

### 获取字典数据

**请求:**

```bash
curl -X GET http://localhost:8000/api/system/dicts/?code=gender \
  -H "Authorization: Bearer <token>"
```

**响应:**

```json
{
  "results": [
    {
      "code": "gender",
      "name": "Gender",
      "items": [
        {"label": "Male", "value": "1"},
        {"label": "Female", "value": "2"}
      ]
    }
  ]
}
```

## 4. 环境依赖

*   Python 3.8+
*   Django 4.2+
*   djangorestframework
*   drf-spectacular (API 文档生成)

## 5. 测试指引

运行单元测试：

```bash
python manage.py test apps.system
```

## 6. 更新日志

| 版本 | 日期 | 说明 |
| :--- | :--- | :--- |
| v1.0.0 | 2023-10-01 | 初始版本，包含配置、字典、日志与仪表盘 |
