# Auth (权限管理模块)

## 1. 应用概述 (Overview)
Auth 模块是系统的核心权限管理组件，提供用户、角色、权限、菜单的统一管理功能。它实现了基于角色的访问控制，支持动态菜单生成和操作日志审计，确保系统的安全性和可配置性。

### 核心功能 (Features)
- **用户管理 (User Management)**: 用户的增删改查、密码重置、状态管控。
- **角色管理 (Role Management)**: 自定义角色 (Group)，支持批量分配权限。
- **权限控制 (Permission Control)**: 基于 Django 默认权限系统，细粒度控制模型访问。
- **动态菜单 (Dynamic Menu)**: 支持无限级菜单树配置，根据用户权限动态返回前端菜单结构。
- **操作审计 (Audit Log)**: 记录关键操作日志 (IP, User, Action, Params, Result)。
- **认证服务 (Authentication)**: 集成 JWT (JSON Web Token) 登录认证与令牌刷新。

## 2. 技术栈与架构 (Tech Stack & Architecture)

### 技术栈
- **框架**: Django REST Framework
- **认证**: SimpleJWT (JWT Authentication)
- **数据模型**: Django Auth (User, Group, Permission)

### 架构说明
模块深度集成 Django 内置的 `contrib.auth` 系统：
- **User**: 扩展自 Django User，增加关联信息。
- **Role**: 映射为 Django Group，作为权限集合的容器。
- **Permission**: 使用 Django Permission 模型。
- **Menu**: 自定义模型，与 Permission 关联实现菜单级权限控制。

## 3. 安装与配置 (Installation)

### 前置要求
- Python 3.10+
- Django 4.x+

### 配置步骤
1.  **添加应用**:
    ```python
    INSTALLED_APPS = [
        ...,
        'rest_framework_simplejwt',
        'apps.auth',
    ]
    ```

2.  **配置 JWT**:
    在 `settings.py` 中配置 `SIMPLE_JWT` 参数 (有效期, 签名密钥等)。

3.  **运行迁移**:
    ```bash
    python manage.py migrate auth
    ```

## 4. API 接口说明 (API Reference)

### 4.1 用户登录 (Login)
- **URL**: `/api/auth/login/`
- **Method**: `POST`
- **Auth**: None

#### 请求参数
| 参数名 | 类型 | 必填 | 说明 |
| :--- | :--- | :--- | :--- |
| `username` | string | 是 | 用户名 |
| `password` | string | 是 | 密码 |

#### 响应示例
```json
{
    "refresh": "eyJ0...",
    "access": "eyJ0..."
}
```

### 4.2 获取当前用户信息 (Get Me)
- **URL**: `/api/users/me/`
- **Method**: `GET`
- **Auth**: Bearer Token

#### 响应示例
```json
{
    "id": 1,
    "username": "admin",
    "menus": [ ... ],
    "permissions": [ "auth.add_user", ... ]
}
```

### 4.3 角色管理 (Role CRUD)
- **URL**: `/api/roles/`
- **Method**: `GET` / `POST` / `PUT` / `DELETE`

#### 创建角色示例
```json
{
    "name": "Editor",
    "permission_ids": [1, 2, 3]
}
```

### 4.4 菜单管理 (Menu CRUD)
- **URL**: `/api/auth/menus/`
- **Method**: `GET` / `POST`

#### 响应示例 (树形结构)
```json
[
    {
        "id": 1,
        "name": "System",
        "children": [
            {
                "id": 2,
                "name": "Users",
                "path": "/system/users"
            }
        ]
    }
]
```

## 5. 典型使用场景 (Usage Scenarios)

### 场景一：创建新用户并分配角色
```python
import requests

base_url = "http://localhost:8000/api/auth"
headers = {"Authorization": "Bearer ADMIN_TOKEN"}

# 1. 创建角色 (如果不存在)
role_data = {"name": "Auditor", "permission_ids": [10, 11]}
role_res = requests.post(f"{base_url}/roles/", json=role_data, headers=headers)
role_id = role_res.json()['id']

# 2. 创建用户
user_data = {
    "username": "new_user",
    "password": "strong_password",
    "group_ids": [role_id]
}
requests.post(f"{base_url}/users/", json=user_data, headers=headers)
```

## 6. 贡献指南 (Contribution)
- 欢迎增加 LDAP 集成支持。
- 修改 Menu 模型时请注意维护 `parent` 字段的完整性。

## 7. 更新日志 (Changelog)
- **v1.0**: 基础版本，包含用户、角色、菜单管理及 JWT 认证。
