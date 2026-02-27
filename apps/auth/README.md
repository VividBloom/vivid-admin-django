# Auth App

## 1. 功能概述

`auth` 应用主要负责系统的认证与授权管理，核心功能包括：

*   **JWT 认证**：基于 `rest_framework_simplejwt` 实现的用户登录与令牌刷新。
*   **用户管理**：提供用户的增删改查接口，支持权限分配。
*   **角色管理**：基于 Django Group 扩展的角色管理，支持权限分配。
*   **权限管理**：提供系统权限的只读查询接口。
*   **菜单管理**：提供前端动态菜单的配置与查询接口，支持权限过滤。

## 2. API 清单

### 认证模块

| 接口名称 | URL | 方法 | 请求格式 | 响应格式 | 权限要求 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 获取 Token | `/api/auth/login/` | POST | JSON | JSON | 无需认证 |
| 刷新 Token | `/api/auth/refresh/` | POST | JSON | JSON | 无需认证 |

### 用户模块

| 接口名称 | URL | 方法 | 请求格式 | 响应格式 | 权限要求 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 用户列表 | `/api/users/` | GET | - | JSON | IsAuthenticated |
| 创建用户 | `/api/users/` | POST | JSON | JSON | IsAuthenticated |
| 用户详情 | `/api/users/{id}/` | GET | - | JSON | IsAuthenticated |
| 更新用户 | `/api/users/{id}/` | PUT/PATCH | JSON | JSON | IsAuthenticated |
| 删除用户 | `/api/users/{id}/` | DELETE | - | - | IsAuthenticated |
| 当前用户信息 | `/api/users/me/` | GET | - | JSON | IsAuthenticated |

### 角色模块

| 接口名称 | URL | 方法 | 请求格式 | 响应格式 | 权限要求 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 角色列表 | `/api/roles/` | GET | - | JSON | IsAuthenticated |
| 创建角色 | `/api/roles/` | POST | JSON | JSON | IsAuthenticated |
| 角色详情 | `/api/roles/{id}/` | GET | - | JSON | IsAuthenticated |
| 更新角色 | `/api/roles/{id}/` | PUT/PATCH | JSON | JSON | IsAuthenticated |
| 删除角色 | `/api/roles/{id}/` | DELETE | - | - | IsAuthenticated |

### 菜单模块

| 接口名称 | URL | 方法 | 请求格式 | 响应格式 | 权限要求 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 菜单列表 | `/api/menus/` | GET | - | JSON | IsAuthenticated |
| 创建菜单 | `/api/menus/` | POST | JSON | JSON | IsAuthenticated |
| 菜单详情 | `/api/menus/{id}/` | GET | - | JSON | IsAuthenticated |
| 更新菜单 | `/api/menus/{id}/` | PUT/PATCH | JSON | JSON | IsAuthenticated |
| 删除菜单 | `/api/menus/{id}/` | DELETE | - | - | IsAuthenticated |

## 3. 使用案例

### 获取 Token (登录)

**请求:**

```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "password123"}'
```

**响应:**

```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

### 获取当前用户信息

**请求:**

```bash
curl -X GET http://localhost:8000/api/users/me/ \
  -H "Authorization: Bearer <your_access_token>"
```

**响应:**

```json
{
  "id": 1,
  "username": "admin",
  "email": "admin@example.com",
  "permissions": ["auth.add_user", "auth.change_user"],
  "menus": [
    {
      "id": 1,
      "name": "Dashboard",
      "path": "/dashboard",
      "children": []
    }
  ]
}
```

## 4. 环境依赖

*   Python 3.8+
*   Django 4.2+
*   djangorestframework
*   djangorestframework-simplejwt

## 5. 测试指引

运行单元测试：

```bash
python manage.py test apps.auth
```

## 6. 更新日志

| 版本 | 日期 | 说明 |
| :--- | :--- | :--- |
| v1.0.0 | 2023-10-01 | 初始版本，包含基础认证与权限管理功能 |
