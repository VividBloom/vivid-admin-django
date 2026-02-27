# Users App

## 1. 功能概述

`users` 应用负责定义核心用户模型与角色权限管理，核心功能包括：

*   **自定义用户模型**：扩展 Django 默认用户，增加手机号、头像等字段，并继承 `BaseAuditModel`。
*   **角色管理**：基于 Django Group 实现的角色模型代理，便于后续扩展。
*   **权限管理**：提供系统权限的查询与分配功能。

## 2. API 清单

### 用户模块

| 接口名称 | URL | 方法 | 请求格式 | 响应格式 | 权限要求 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 用户列表 | `/api/users/users/` | GET | - | JSON | IsAuthenticated |
| 创建用户 | `/api/users/users/` | POST | JSON | JSON | IsAuthenticated |
| 用户详情 | `/api/users/users/{id}/` | GET | - | JSON | IsAuthenticated |
| 更新用户 | `/api/users/users/{id}/` | PUT/PATCH | JSON | JSON | IsAuthenticated |
| 删除用户 | `/api/users/users/{id}/` | DELETE | - | - | IsAuthenticated |
| 当前用户信息 | `/api/users/users/me/` | GET | - | JSON | IsAuthenticated |

### 角色模块

| 接口名称 | URL | 方法 | 请求格式 | 响应格式 | 权限要求 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 角色列表 | `/api/users/roles/` | GET | - | JSON | IsAuthenticated |
| 创建角色 | `/api/users/roles/` | POST | JSON | JSON | IsAuthenticated |
| 角色详情 | `/api/users/roles/{id}/` | GET | - | JSON | IsAuthenticated |
| 更新角色 | `/api/users/roles/{id}/` | PUT/PATCH | JSON | JSON | IsAuthenticated |
| 删除角色 | `/api/users/roles/{id}/` | DELETE | - | - | IsAuthenticated |

### 权限模块

| 接口名称 | URL | 方法 | 请求格式 | 响应格式 | 权限要求 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 权限列表 | `/api/users/permissions/` | GET | - | JSON | IsAuthenticated |

## 3. 使用案例

### 查询当前用户

**请求:**

```bash
curl -X GET http://localhost:8000/api/users/users/me/ \
  -H "Authorization: Bearer <token>"
```

**响应:**

```json
{
  "id": 1,
  "username": "admin",
  "email": "admin@example.com",
  "phone": "13800138000",
  "avatar": "/media/avatars/default.png",
  "roles": [1],
  "role_names": ["Admin"],
  "date_joined": "2023-01-01T00:00:00Z"
}
```

### 创建新角色

**请求:**

```bash
curl -X POST http://localhost:8000/api/users/roles/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Editor",
    "permissions": [10, 11, 12]
  }'
```

**响应:**

```json
{
  "id": 2,
  "name": "Editor",
  "permissions": [10, 11, 12]
}
```

## 4. 环境依赖

*   Python 3.8+
*   Django 4.2+
*   djangorestframework
*   Pillow (用于头像处理)

## 5. 测试指引

运行单元测试：

```bash
python manage.py test apps.users
```

## 6. 更新日志

| 版本 | 日期 | 说明 |
| :--- | :--- | :--- |
| v1.0.0 | 2023-10-01 | 初始版本，包含自定义用户模型与角色权限接口 |
