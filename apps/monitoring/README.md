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


## 前端调用示例

### Worker 状态 (GET)

#### 前端调用示例

```javascript
/**
 * 接口名称: Worker 状态
 * 目标URL: `/api/monitoring/celery/workers/`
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
    url: '`/api/monitoring/celery/workers/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    params: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending GET request to `/api/monitoring/celery/workers/`...`);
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


### 队列统计 (GET)

#### 前端调用示例

```javascript
/**
 * 接口名称: 队列统计
 * 目标URL: `/api/monitoring/celery/queue_stats/`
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
    url: '`/api/monitoring/celery/queue_stats/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    params: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending GET request to `/api/monitoring/celery/queue_stats/`...`);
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


### 任务列表 (GET)

#### 前端调用示例

```javascript
/**
 * 接口名称: 任务列表
 * 目标URL: `/api/monitoring/tasks/`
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
    url: '`/api/monitoring/tasks/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    params: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending GET request to `/api/monitoring/tasks/`...`);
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


### 任务详情 (GET)

#### 前端调用示例

```javascript
/**
 * 接口名称: 任务详情
 * 目标URL: `/api/monitoring/tasks/{id}/`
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
    url: '`/api/monitoring/tasks/{id}/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    params: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending GET request to `/api/monitoring/tasks/{id}/`...`);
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

<!-- AUTO-GENERATED: START -->
## 接口列表

| 接口名称 | URL | 方法 | 简述 |
| --- | --- | --- | --- |
| monitoring_celery_queue_stats_retrieve | `/api/monitoring/celery/queue_stats/` | `GET` | None |
| monitoring_celery_workers_retrieve | `/api/monitoring/celery/workers/` | `GET` | None |
| monitoring_tasks_list | `/api/monitoring/tasks/` | `GET` | None |
| monitoring_tasks_retrieve | `/api/monitoring/tasks/{id}/` | `GET` | None |

## 前端调用示例

### monitoring_celery_queue_stats_retrieve (GET)

Axios 示例：
```javascript
import axios from 'axios';

const client = axios.create({
  baseURL: 'http://localhost:8000',
  timeout: 5000,
  headers: { 'Content-Type': 'application/json' }
});

async function callApi() {
  try {
    const res = await client.request({
      method: 'GET',
      url: '/api/monitoring/celery/queue_stats/',
      params: {}
    });
    console.log(res.data); // { code, message, data }
  } catch (e) {
    if (e.response) console.error(e.response.data); // 标准化错误 { code, message }
    else console.error(e.message);
  }
}
callApi();
```

Fetch 示例：
```javascript
async function callApi() {
  try {
    const res = await fetch('/api/monitoring/celery/queue_stats/', {
      method: 'GET',
      headers: { 'Content-Type': 'application/json' },

    });
    const data = await res.json();
    console.log(data); // { code, message, data }
  } catch (e) {
    console.error(e);
  }
}
callApi();
```

### monitoring_celery_workers_retrieve (GET)

Axios 示例：
```javascript
import axios from 'axios';

const client = axios.create({
  baseURL: 'http://localhost:8000',
  timeout: 5000,
  headers: { 'Content-Type': 'application/json' }
});

async function callApi() {
  try {
    const res = await client.request({
      method: 'GET',
      url: '/api/monitoring/celery/workers/',
      params: {}
    });
    console.log(res.data); // { code, message, data }
  } catch (e) {
    if (e.response) console.error(e.response.data); // 标准化错误 { code, message }
    else console.error(e.message);
  }
}
callApi();
```

Fetch 示例：
```javascript
async function callApi() {
  try {
    const res = await fetch('/api/monitoring/celery/workers/', {
      method: 'GET',
      headers: { 'Content-Type': 'application/json' },

    });
    const data = await res.json();
    console.log(data); // { code, message, data }
  } catch (e) {
    console.error(e);
  }
}
callApi();
```

### monitoring_tasks_list (GET)

Axios 示例：
```javascript
import axios from 'axios';

const client = axios.create({
  baseURL: 'http://localhost:8000',
  timeout: 5000,
  headers: { 'Content-Type': 'application/json' }
});

async function callApi() {
  try {
    const res = await client.request({
      method: 'GET',
      url: '/api/monitoring/tasks/',
      params: {}
    });
    console.log(res.data); // { code, message, data }
  } catch (e) {
    if (e.response) console.error(e.response.data); // 标准化错误 { code, message }
    else console.error(e.message);
  }
}
callApi();
```

Fetch 示例：
```javascript
async function callApi() {
  try {
    const res = await fetch('/api/monitoring/tasks/', {
      method: 'GET',
      headers: { 'Content-Type': 'application/json' },

    });
    const data = await res.json();
    console.log(data); // { code, message, data }
  } catch (e) {
    console.error(e);
  }
}
callApi();
```

### monitoring_tasks_retrieve (GET)

Axios 示例：
```javascript
import axios from 'axios';

const client = axios.create({
  baseURL: 'http://localhost:8000',
  timeout: 5000,
  headers: { 'Content-Type': 'application/json' }
});

async function callApi() {
  try {
    const res = await client.request({
      method: 'GET',
      url: '/api/monitoring/tasks/{id}/',
      params: {}
    });
    console.log(res.data); // { code, message, data }
  } catch (e) {
    if (e.response) console.error(e.response.data); // 标准化错误 { code, message }
    else console.error(e.message);
  }
}
callApi();
```

Fetch 示例：
```javascript
async function callApi() {
  try {
    const res = await fetch('/api/monitoring/tasks/{id}/', {
      method: 'GET',
      headers: { 'Content-Type': 'application/json' },

    });
    const data = await res.json();
    console.log(data); // { code, message, data }
  } catch (e) {
    console.error(e);
  }
}
callApi();
```

## 统一响应格式

所有接口返回以下统一结构：

```json
{ "code": 200, "message": "success", "data": {} }
```

错误响应示例：

```json
{ "code": 400, "message": "参数校验失败", "data": null }
```

## 常见错误说明
- 400 参数错误（ValidationError）
- 401 未认证（NotAuthenticated/InvalidToken）
- 403 权限不足（PermissionDenied）
- 404 资源不存在（NotFound/ObjectDoesNotExist）
- 405 方法不允许（MethodNotAllowed）
- 429 请求过于频繁（Throttled）
- 500 服务器内部错误
<!-- AUTO-GENERATED: END -->

