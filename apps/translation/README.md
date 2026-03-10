# Translation App

## 1. 功能概述

`translation` 应用提供基于大语言模型（LLM）的智能翻译服务，核心功能包括：

*   **多模型支持**：支持 Ollama, vLLM, OpenAI 等多种 LLM 后端配置。
*   **文本翻译**：提供实时同步翻译与异步批量翻译接口。
*   **术语库管理**：支持自定义术语对照表，确保专业词汇翻译准确。
*   **翻译记忆**：内置翻译结果缓存机制，提升重复内容的响应速度。

## 2. API 清单

### 翻译任务模块

| 接口名称 | URL | 方法 | 请求格式 | 响应格式 | 权限要求 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 文本翻译 | `/api/translation/tasks/text/` | POST | JSON | JSON | IsAuthenticated |
| 批量翻译 | `/api/translation/tasks/batch/` | POST | JSON | JSON | IsAuthenticated |
| 任务列表 | `/api/translation/tasks/` | GET | - | JSON | IsAuthenticated |
| 任务详情 | `/api/translation/tasks/{id}/` | GET | - | JSON | IsAuthenticated |

### 配置模块

| 接口名称 | URL | 方法 | 请求格式 | 响应格式 | 权限要求 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| LLM 配置列表 | `/api/translation/configs/` | GET | - | JSON | IsAuthenticated |
| 术语库列表 | `/api/translation/glossary/` | GET | - | JSON | IsAuthenticated |

## 3. 使用案例

### 文本翻译 (同步模式)

**请求:**

```bash
curl -X POST http://localhost:8000/api/translation/tasks/text/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Hello world, this is a test.",
    "source_lang": "en",
    "target_lang": "zh",
    "async_mode": false
  }'
```

**响应:**

```json
{
  "original_text": "Hello world, this is a test.",
  "translated_text": "你好世界，这是一个测试。",
  "source_lang": "en",
  "target_lang": "zh"
}
```

### 创建异步翻译任务

**请求:**

```bash
curl -X POST http://localhost:8000/api/translation/tasks/text/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "This is a long text...",
    "target_lang": "fr",
    "async_mode": true
  }'
```

**响应:**

```json
{
  "task_id": "uuid...",
  "status": "pending",
  "message": "Translation task created successfully."
}
```

## 4. 环境依赖

*   Python 3.8+
*   Django 4.2+
*   celery
*   redis (作为消息队列)
*   LLM 服务端 (Ollama/vLLM/OpenAI)

## 5. 测试指引

运行单元测试：

```bash
python manage.py test apps.translation
```

## 6. 更新日志

| 版本 | 日期 | 说明 |
| :--- | :--- | :--- |
| v1.0.0 | 2023-10-01 | 初始版本，支持多模型配置与文本翻译 |


## 前端调用示例

### 文本翻译 (POST)

#### 前端调用示例

```javascript
/**
 * 接口名称: 文本翻译
 * 目标URL: `/api/translation/tasks/text/`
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
    url: '`/api/translation/tasks/text/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    data: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending POST request to `/api/translation/tasks/text/`...`);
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


### 批量翻译 (POST)

#### 前端调用示例

```javascript
/**
 * 接口名称: 批量翻译
 * 目标URL: `/api/translation/tasks/batch/`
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
    url: '`/api/translation/tasks/batch/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    data: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending POST request to `/api/translation/tasks/batch/`...`);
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
 * 目标URL: `/api/translation/tasks/`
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
    url: '`/api/translation/tasks/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    params: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending GET request to `/api/translation/tasks/`...`);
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
 * 目标URL: `/api/translation/tasks/{id}/`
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
    url: '`/api/translation/tasks/{id}/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    params: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending GET request to `/api/translation/tasks/{id}/`...`);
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


### LLM 配置列表 (GET)

#### 前端调用示例

```javascript
/**
 * 接口名称: LLM 配置列表
 * 目标URL: `/api/translation/configs/`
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
    url: '`/api/translation/configs/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    params: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending GET request to `/api/translation/configs/`...`);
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


### 术语库列表 (GET)

#### 前端调用示例

```javascript
/**
 * 接口名称: 术语库列表
 * 目标URL: `/api/translation/glossary/`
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
    url: '`/api/translation/glossary/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    params: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending GET request to `/api/translation/glossary/`...`);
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

