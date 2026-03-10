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


## 前端调用示例

### 用户列表 (GET)

#### 前端调用示例

```javascript
/**
 * 接口名称: 用户列表
 * 目标URL: `/api/users/users/`
 * 请求方法: GET
 * 运行说明: 请确保项目中已安装 axios (npm install axios)，并已获取有效的认证 Token (如需)。
 * 预期输出: 控制台输出接口响应数据，或在请求失败时输出错误详情。
 */

import axios from 'axios';

// 创建 axios 实例
const client = axios.create({
    baseURL: 'http://localhost:8000', // 请根据实际环境调整
    timeout: 5000,
    headers: {
        'Content-Type': 'application/json',
        // 'X-CSRFToken': '...' // 如果使用 Session 认证，请在此添加 CSRF Token
    }
});

// 请求参数示例
const requestConfig = {
    method: 'GET',
    url: '`/api/users/users/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    params: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending GET request to `/api/users/users/`...`);
        const response = await client(requestConfig);
        console.log('Response Status:', response.status);
        console.log('Response Data:', JSON.stringify(response.data, null, 2));
    } catch (error) {
        if (error.response) {
            // 服务器返回了状态码，但超出了 2xx 范围
            console.error('Error Status:', error.response.status);
            console.error('Error Data:', error.response.data);
        } else if (error.request) {
            // 请求已发出，但没有收到响应
            console.error('No response received:', error.request);
        } else {
            // 设置请求时触发了错误
            console.error('Request Error:', error.message);
        }
    }
}

executeRequest();
```


### 创建用户 (POST)

#### 前端调用示例

```javascript
/**
 * 接口名称: 创建用户
 * 目标URL: `/api/users/users/`
 * 请求方法: POST
 * 运行说明: 请确保项目中已安装 axios (npm install axios)，并已获取有效的认证 Token (如需)。
 * 预期输出: 控制台输出接口响应数据，或在请求失败时输出错误详情。
 */

import axios from 'axios';

// 创建 axios 实例
const client = axios.create({
    baseURL: 'http://localhost:8000', // 请根据实际环境调整
    timeout: 5000,
    headers: {
        'Content-Type': 'application/json',
        // 'X-CSRFToken': '...' // 如果使用 Session 认证，请在此添加 CSRF Token
    }
});

// 请求参数示例
const requestConfig = {
    method: 'POST',
    url: '`/api/users/users/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    data: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending POST request to `/api/users/users/`...`);
        const response = await client(requestConfig);
        console.log('Response Status:', response.status);
        console.log('Response Data:', JSON.stringify(response.data, null, 2));
    } catch (error) {
        if (error.response) {
            // 服务器返回了状态码，但超出了 2xx 范围
            console.error('Error Status:', error.response.status);
            console.error('Error Data:', error.response.data);
        } else if (error.request) {
            // 请求已发出，但没有收到响应
            console.error('No response received:', error.request);
        } else {
            // 设置请求时触发了错误
            console.error('Request Error:', error.message);
        }
    }
}

executeRequest();
```


### 用户详情 (GET)

#### 前端调用示例

```javascript
/**
 * 接口名称: 用户详情
 * 目标URL: `/api/users/users/{id}/`
 * 请求方法: GET
 * 运行说明: 请确保项目中已安装 axios (npm install axios)，并已获取有效的认证 Token (如需)。
 * 预期输出: 控制台输出接口响应数据，或在请求失败时输出错误详情。
 */

import axios from 'axios';

// 创建 axios 实例
const client = axios.create({
    baseURL: 'http://localhost:8000', // 请根据实际环境调整
    timeout: 5000,
    headers: {
        'Content-Type': 'application/json',
        // 'X-CSRFToken': '...' // 如果使用 Session 认证，请在此添加 CSRF Token
    }
});

// 请求参数示例
const requestConfig = {
    method: 'GET',
    url: '`/api/users/users/{id}/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    params: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending GET request to `/api/users/users/{id}/`...`);
        const response = await client(requestConfig);
        console.log('Response Status:', response.status);
        console.log('Response Data:', JSON.stringify(response.data, null, 2));
    } catch (error) {
        if (error.response) {
            // 服务器返回了状态码，但超出了 2xx 范围
            console.error('Error Status:', error.response.status);
            console.error('Error Data:', error.response.data);
        } else if (error.request) {
            // 请求已发出，但没有收到响应
            console.error('No response received:', error.request);
        } else {
            // 设置请求时触发了错误
            console.error('Request Error:', error.message);
        }
    }
}

executeRequest();
```


### 更新用户 (PUT)

#### 前端调用示例

```javascript
/**
 * 接口名称: 更新用户
 * 目标URL: `/api/users/users/{id}/`
 * 请求方法: PUT
 * 运行说明: 请确保项目中已安装 axios (npm install axios)，并已获取有效的认证 Token (如需)。
 * 预期输出: 控制台输出接口响应数据，或在请求失败时输出错误详情。
 */

import axios from 'axios';

// 创建 axios 实例
const client = axios.create({
    baseURL: 'http://localhost:8000', // 请根据实际环境调整
    timeout: 5000,
    headers: {
        'Content-Type': 'application/json',
        // 'X-CSRFToken': '...' // 如果使用 Session 认证，请在此添加 CSRF Token
    }
});

// 请求参数示例
const requestConfig = {
    method: 'PUT',
    url: '`/api/users/users/{id}/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    data: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending PUT request to `/api/users/users/{id}/`...`);
        const response = await client(requestConfig);
        console.log('Response Status:', response.status);
        console.log('Response Data:', JSON.stringify(response.data, null, 2));
    } catch (error) {
        if (error.response) {
            // 服务器返回了状态码，但超出了 2xx 范围
            console.error('Error Status:', error.response.status);
            console.error('Error Data:', error.response.data);
        } else if (error.request) {
            // 请求已发出，但没有收到响应
            console.error('No response received:', error.request);
        } else {
            // 设置请求时触发了错误
            console.error('Request Error:', error.message);
        }
    }
}

executeRequest();
```


### 删除用户 (DELETE)

#### 前端调用示例

```javascript
/**
 * 接口名称: 删除用户
 * 目标URL: `/api/users/users/{id}/`
 * 请求方法: DELETE
 * 运行说明: 请确保项目中已安装 axios (npm install axios)，并已获取有效的认证 Token (如需)。
 * 预期输出: 控制台输出接口响应数据，或在请求失败时输出错误详情。
 */

import axios from 'axios';

// 创建 axios 实例
const client = axios.create({
    baseURL: 'http://localhost:8000', // 请根据实际环境调整
    timeout: 5000,
    headers: {
        'Content-Type': 'application/json',
        // 'X-CSRFToken': '...' // 如果使用 Session 认证，请在此添加 CSRF Token
    }
});

// 请求参数示例
const requestConfig = {
    method: 'DELETE',
    url: '`/api/users/users/{id}/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    data: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending DELETE request to `/api/users/users/{id}/`...`);
        const response = await client(requestConfig);
        console.log('Response Status:', response.status);
        console.log('Response Data:', JSON.stringify(response.data, null, 2));
    } catch (error) {
        if (error.response) {
            // 服务器返回了状态码，但超出了 2xx 范围
            console.error('Error Status:', error.response.status);
            console.error('Error Data:', error.response.data);
        } else if (error.request) {
            // 请求已发出，但没有收到响应
            console.error('No response received:', error.request);
        } else {
            // 设置请求时触发了错误
            console.error('Request Error:', error.message);
        }
    }
}

executeRequest();
```


### 当前用户信息 (GET)

#### 前端调用示例

```javascript
/**
 * 接口名称: 当前用户信息
 * 目标URL: `/api/users/users/me/`
 * 请求方法: GET
 * 运行说明: 请确保项目中已安装 axios (npm install axios)，并已获取有效的认证 Token (如需)。
 * 预期输出: 控制台输出接口响应数据，或在请求失败时输出错误详情。
 */

import axios from 'axios';

// 创建 axios 实例
const client = axios.create({
    baseURL: 'http://localhost:8000', // 请根据实际环境调整
    timeout: 5000,
    headers: {
        'Content-Type': 'application/json',
        // 'X-CSRFToken': '...' // 如果使用 Session 认证，请在此添加 CSRF Token
    }
});

// 请求参数示例
const requestConfig = {
    method: 'GET',
    url: '`/api/users/users/me/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    params: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending GET request to `/api/users/users/me/`...`);
        const response = await client(requestConfig);
        console.log('Response Status:', response.status);
        console.log('Response Data:', JSON.stringify(response.data, null, 2));
    } catch (error) {
        if (error.response) {
            // 服务器返回了状态码，但超出了 2xx 范围
            console.error('Error Status:', error.response.status);
            console.error('Error Data:', error.response.data);
        } else if (error.request) {
            // 请求已发出，但没有收到响应
            console.error('No response received:', error.request);
        } else {
            // 设置请求时触发了错误
            console.error('Request Error:', error.message);
        }
    }
}

executeRequest();
```


### 角色列表 (GET)

#### 前端调用示例

```javascript
/**
 * 接口名称: 角色列表
 * 目标URL: `/api/users/roles/`
 * 请求方法: GET
 * 运行说明: 请确保项目中已安装 axios (npm install axios)，并已获取有效的认证 Token (如需)。
 * 预期输出: 控制台输出接口响应数据，或在请求失败时输出错误详情。
 */

import axios from 'axios';

// 创建 axios 实例
const client = axios.create({
    baseURL: 'http://localhost:8000', // 请根据实际环境调整
    timeout: 5000,
    headers: {
        'Content-Type': 'application/json',
        // 'X-CSRFToken': '...' // 如果使用 Session 认证，请在此添加 CSRF Token
    }
});

// 请求参数示例
const requestConfig = {
    method: 'GET',
    url: '`/api/users/roles/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    params: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending GET request to `/api/users/roles/`...`);
        const response = await client(requestConfig);
        console.log('Response Status:', response.status);
        console.log('Response Data:', JSON.stringify(response.data, null, 2));
    } catch (error) {
        if (error.response) {
            // 服务器返回了状态码，但超出了 2xx 范围
            console.error('Error Status:', error.response.status);
            console.error('Error Data:', error.response.data);
        } else if (error.request) {
            // 请求已发出，但没有收到响应
            console.error('No response received:', error.request);
        } else {
            // 设置请求时触发了错误
            console.error('Request Error:', error.message);
        }
    }
}

executeRequest();
```


### 角色详情 (GET)

#### 前端调用示例

```javascript
/**
 * 接口名称: 角色详情
 * 目标URL: `/api/users/roles/{id}/`
 * 请求方法: GET
 * 运行说明: 请确保项目中已安装 axios (npm install axios)，并已获取有效的认证 Token (如需)。
 * 预期输出: 控制台输出接口响应数据，或在请求失败时输出错误详情。
 */

import axios from 'axios';

// 创建 axios 实例
const client = axios.create({
    baseURL: 'http://localhost:8000', // 请根据实际环境调整
    timeout: 5000,
    headers: {
        'Content-Type': 'application/json',
        // 'X-CSRFToken': '...' // 如果使用 Session 认证，请在此添加 CSRF Token
    }
});

// 请求参数示例
const requestConfig = {
    method: 'GET',
    url: '`/api/users/roles/{id}/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    params: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending GET request to `/api/users/roles/{id}/`...`);
        const response = await client(requestConfig);
        console.log('Response Status:', response.status);
        console.log('Response Data:', JSON.stringify(response.data, null, 2));
    } catch (error) {
        if (error.response) {
            // 服务器返回了状态码，但超出了 2xx 范围
            console.error('Error Status:', error.response.status);
            console.error('Error Data:', error.response.data);
        } else if (error.request) {
            // 请求已发出，但没有收到响应
            console.error('No response received:', error.request);
        } else {
            // 设置请求时触发了错误
            console.error('Request Error:', error.message);
        }
    }
}

executeRequest();
```


### 权限列表 (GET)

#### 前端调用示例

```javascript
/**
 * 接口名称: 权限列表
 * 目标URL: `/api/users/permissions/`
 * 请求方法: GET
 * 运行说明: 请确保项目中已安装 axios (npm install axios)，并已获取有效的认证 Token (如需)。
 * 预期输出: 控制台输出接口响应数据，或在请求失败时输出错误详情。
 */

import axios from 'axios';

// 创建 axios 实例
const client = axios.create({
    baseURL: 'http://localhost:8000', // 请根据实际环境调整
    timeout: 5000,
    headers: {
        'Content-Type': 'application/json',
        // 'X-CSRFToken': '...' // 如果使用 Session 认证，请在此添加 CSRF Token
    }
});

// 请求参数示例
const requestConfig = {
    method: 'GET',
    url: '`/api/users/permissions/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    params: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending GET request to `/api/users/permissions/`...`);
        const response = await client(requestConfig);
        console.log('Response Status:', response.status);
        console.log('Response Data:', JSON.stringify(response.data, null, 2));
    } catch (error) {
        if (error.response) {
            // 服务器返回了状态码，但超出了 2xx 范围
            console.error('Error Status:', error.response.status);
            console.error('Error Data:', error.response.data);
        } else if (error.request) {
            // 请求已发出，但没有收到响应
            console.error('No response received:', error.request);
        } else {
            // 设置请求时触发了错误
            console.error('Request Error:', error.message);
        }
    }
}

executeRequest();
```

