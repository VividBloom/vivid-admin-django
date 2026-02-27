# VAdmin App

## 1. 功能概述

`vadmin` 应用是一个高度定制化的管理后台框架，旨在提供比 Django 原生 Admin 更现代、更易用的交互体验，核心功能包括：

*   **现代化后台界面**：基于 Bootstrap 5 的响应式设计，适配移动端与桌面端。
*   **内联编辑增强**：复刻并增强了 Django Admin 的 Inline 编辑功能，支持批量保存与验证。
*   **系统配置 API**：提供动态调整系统参数的 RESTful 接口。
*   **操作审计**：记录并展示管理员的操作日志与统计数据。

## 2. API 清单

### 系统配置模块

| 接口名称 | URL | 方法 | 请求格式 | 响应格式 | 权限要求 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 配置列表 | `/api/vadmin/settings/` | GET | - | JSON | IsAdminUser |
| 创建配置 | `/api/vadmin/settings/` | POST | JSON | JSON | IsAdminUser |
| 更新配置 | `/api/vadmin/settings/{id}/` | PUT/PATCH | JSON | JSON | IsAdminUser |
| 删除配置 | `/api/vadmin/settings/{id}/` | DELETE | - | - | IsAdminUser |

### 审计日志模块

| 接口名称 | URL | 方法 | 请求格式 | 响应格式 | 权限要求 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 日志列表 | `/api/vadmin/logs/` | GET | - | JSON | IsAdminUser |
| 日志详情 | `/api/vadmin/logs/{id}/` | GET | - | JSON | IsAdminUser |
| 仪表盘统计 | `/api/vadmin/logs/stats/` | GET | - | JSON | IsAdminUser |

## 3. 使用案例

### 获取系统配置

**请求:**

```bash
curl -X GET http://localhost:8000/api/vadmin/settings/ \
  -H "Authorization: Bearer <admin_token>"
```

**响应:**

```json
{
  "results": [
    {
      "key": "site_title",
      "value": "Vivid Admin Panel",
      "description": "The title displayed on the dashboard",
      "is_public": true
    }
  ]
}
```

### 获取仪表盘统计

**请求:**

```bash
curl -X GET http://localhost:8000/api/vadmin/logs/stats/ \
  -H "Authorization: Bearer <admin_token>"
```

**响应:**

```json
{
  "total_users": 150,
  "total_logs": 2500,
  "recent_activity": [...]
}
```

## 4. 环境依赖

*   Python 3.8+
*   Django 4.2+
*   djangorestframework
*   Bootstrap 5 (静态资源)
*   jQuery (静态资源)

## 5. 测试指引

运行单元测试：

```bash
python manage.py test apps.vadmin
```

## 6. 更新日志

| 版本 | 日期 | 说明 |
| :--- | :--- | :--- |
| v1.0.0 | 2023-10-01 | 初始版本，包含响应式界面重构与 API 支持 |
