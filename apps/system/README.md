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


## 前端调用示例

### 配置列表 (GET)

#### 前端调用示例

```javascript
/**
 * 接口名称: 配置列表
 * 目标URL: `/api/system/configs/`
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
    url: '`/api/system/configs/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    params: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending GET request to `/api/system/configs/`...`);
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


### 更新配置 (PUT)

#### 前端调用示例

```javascript
/**
 * 接口名称: 更新配置
 * 目标URL: `/api/system/configs/{id}/`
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
    url: '`/api/system/configs/{id}/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    data: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending PUT request to `/api/system/configs/{id}/`...`);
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


### 字典列表 (GET)

#### 前端调用示例

```javascript
/**
 * 接口名称: 字典列表
 * 目标URL: `/api/system/dicts/`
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
    url: '`/api/system/dicts/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    params: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending GET request to `/api/system/dicts/`...`);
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


### 字典项列表 (GET)

#### 前端调用示例

```javascript
/**
 * 接口名称: 字典项列表
 * 目标URL: `/api/system/dict-items/`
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
    url: '`/api/system/dict-items/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    params: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending GET request to `/api/system/dict-items/`...`);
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


### 日志列表 (GET)

#### 前端调用示例

```javascript
/**
 * 接口名称: 日志列表
 * 目标URL: `/api/system/logs/`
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
    url: '`/api/system/logs/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    params: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending GET request to `/api/system/logs/`...`);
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


### 核心统计 (GET)

#### 前端调用示例

```javascript
/**
 * 接口名称: 核心统计
 * 目标URL: `/api/system/dashboard/stats/`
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
    url: '`/api/system/dashboard/stats/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    params: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending GET request to `/api/system/dashboard/stats/`...`);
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


### 图表数据 (GET)

#### 前端调用示例

```javascript
/**
 * 接口名称: 图表数据
 * 目标URL: `/api/system/dashboard/chart_data/`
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
    url: '`/api/system/dashboard/chart_data/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    params: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending GET request to `/api/system/dashboard/chart_data/`...`);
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

