# Whisper App

## 1. 功能概述

`whisper` 应用集成了 OpenAI 的 Whisper 模型，提供视频语音转写与字幕生成服务，核心功能包括：

*   **视频转写**：支持多种格式的视频文件上传，自动识别语音并转换为文本。
*   **多语言支持**：支持中文、英文、日文等多种语言的识别与翻译。
*   **字幕生成**：自动生成 SRT 格式的中文字幕、英文字幕及双语字幕文件。
*   **异步处理**：利用 Celery 异步处理大文件转写任务，支持状态查询。

## 2. API 清单

### 任务管理模块

| 接口名称 | URL | 方法 | 请求格式 | 响应格式 | 权限要求 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 任务列表 | `/api/whisper/tasks/` | GET | - | JSON | IsAuthenticated |
| 创建任务 (上传) | `/api/whisper/tasks/upload/` | POST | Multipart | JSON | IsAuthenticated |
| 任务详情 | `/api/whisper/tasks/{id}/` | GET | - | JSON | IsAuthenticated |
| 任务状态 | `/api/whisper/tasks/{id}/status/` | GET | - | JSON | IsAuthenticated |
| 下载字幕 | `/api/whisper/tasks/{id}/download_subtitle/` | GET | - | File | IsAuthenticated |
| 语言列表 | `/api/whisper/tasks/languages/` | GET | - | JSON | IsAuthenticated |

## 3. 使用案例

### 上传视频并创建任务

**请求:**

```bash
curl -X POST http://localhost:8000/api/whisper/tasks/upload/ \
  -H "Authorization: Bearer <token>" \
  -F "video_file=@/path/to/meeting.mp4" \
  -F "language=auto"
```

**响应:**

```json
{
  "id": "uuid...",
  "original_filename": "meeting.mp4",
  "status": "pending",
  "created_time": "2023-10-01T12:00:00Z"
}
```

### 下载双语字幕

**请求:**

```bash
curl -X GET "http://localhost:8000/api/whisper/tasks/{uuid}/download_subtitle/?lang=bilingual" \
  -H "Authorization: Bearer <token>" \
  --output meeting.srt
```

## 4. 环境依赖

*   Python 3.8+
*   Django 4.2+
*   celery
*   openai-whisper
*   ffmpeg (系统依赖，用于音视频处理)

## 5. 测试指引

运行单元测试：

```bash
python manage.py test apps.whisper
```

## 6. 更新日志

| 版本 | 日期 | 说明 |
| :--- | :--- | :--- |
| v1.0.0 | 2023-10-01 | 初始版本，支持视频上传与字幕生成 |


## 前端调用示例

### 任务列表 (GET)

#### 前端调用示例

```javascript
/**
 * 接口名称: 任务列表
 * 目标URL: `/api/whisper/tasks/`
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
    url: '`/api/whisper/tasks/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    params: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending GET request to `/api/whisper/tasks/`...`);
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


### 创建任务 (上传) (POST)

#### 前端调用示例

```javascript
/**
 * 接口名称: 创建任务 (上传)
 * 目标URL: `/api/whisper/tasks/upload/`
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
    url: '`/api/whisper/tasks/upload/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    data: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending POST request to `/api/whisper/tasks/upload/`...`);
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
 * 目标URL: `/api/whisper/tasks/{id}/`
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
    url: '`/api/whisper/tasks/{id}/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    params: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending GET request to `/api/whisper/tasks/{id}/`...`);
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


### 任务状态 (GET)

#### 前端调用示例

```javascript
/**
 * 接口名称: 任务状态
 * 目标URL: `/api/whisper/tasks/{id}/status/`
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
    url: '`/api/whisper/tasks/{id}/status/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    params: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending GET request to `/api/whisper/tasks/{id}/status/`...`);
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


### 下载字幕 (GET)

#### 前端调用示例

```javascript
/**
 * 接口名称: 下载字幕
 * 目标URL: `/api/whisper/tasks/{id}/download_subtitle/`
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
    url: '`/api/whisper/tasks/{id}/download_subtitle/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    params: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending GET request to `/api/whisper/tasks/{id}/download_subtitle/`...`);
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


### 语言列表 (GET)

#### 前端调用示例

```javascript
/**
 * 接口名称: 语言列表
 * 目标URL: `/api/whisper/tasks/languages/`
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
    url: '`/api/whisper/tasks/languages/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    params: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending GET request to `/api/whisper/tasks/languages/`...`);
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
| whisper_tasks_list | `/api/whisper/tasks/` | `GET` | None |
| whisper_tasks_create | `/api/whisper/tasks/` | `POST` | None |
| whisper_tasks_languages_retrieve | `/api/whisper/tasks/languages/` | `GET` | None |
| whisper_tasks_upload_create | `/api/whisper/tasks/upload/` | `POST` | None |
| whisper_tasks_destroy | `/api/whisper/tasks/{id}/` | `DELETE` | None |
| whisper_tasks_retrieve | `/api/whisper/tasks/{id}/` | `GET` | None |
| whisper_tasks_partial_update | `/api/whisper/tasks/{id}/` | `PATCH` | None |
| whisper_tasks_update | `/api/whisper/tasks/{id}/` | `PUT` | None |
| whisper_tasks_download_subtitle_retrieve | `/api/whisper/tasks/{id}/download_subtitle/` | `GET` | None |
| whisper_tasks_status_retrieve | `/api/whisper/tasks/{id}/status/` | `GET` | None |

## 前端调用示例

### whisper_tasks_list (GET)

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
      url: '/api/whisper/tasks/',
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
    const res = await fetch('/api/whisper/tasks/', {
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

### whisper_tasks_create (POST)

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
      method: 'POST',
      url: '/api/whisper/tasks/',
      data: {}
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
    const res = await fetch('/api/whisper/tasks/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({})
    });
    const data = await res.json();
    console.log(data); // { code, message, data }
  } catch (e) {
    console.error(e);
  }
}
callApi();
```

### whisper_tasks_languages_retrieve (GET)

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
      url: '/api/whisper/tasks/languages/',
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
    const res = await fetch('/api/whisper/tasks/languages/', {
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

### whisper_tasks_upload_create (POST)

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
      method: 'POST',
      url: '/api/whisper/tasks/upload/',
      data: {}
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
    const res = await fetch('/api/whisper/tasks/upload/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({})
    });
    const data = await res.json();
    console.log(data); // { code, message, data }
  } catch (e) {
    console.error(e);
  }
}
callApi();
```

### whisper_tasks_destroy (DELETE)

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
      method: 'DELETE',
      url: '/api/whisper/tasks/{id}/',
      data: {}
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
    const res = await fetch('/api/whisper/tasks/{id}/', {
      method: 'DELETE',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({})
    });
    const data = await res.json();
    console.log(data); // { code, message, data }
  } catch (e) {
    console.error(e);
  }
}
callApi();
```

### whisper_tasks_retrieve (GET)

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
      url: '/api/whisper/tasks/{id}/',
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
    const res = await fetch('/api/whisper/tasks/{id}/', {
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

### whisper_tasks_partial_update (PATCH)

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
      method: 'PATCH',
      url: '/api/whisper/tasks/{id}/',
      data: {}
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
    const res = await fetch('/api/whisper/tasks/{id}/', {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({})
    });
    const data = await res.json();
    console.log(data); // { code, message, data }
  } catch (e) {
    console.error(e);
  }
}
callApi();
```

### whisper_tasks_update (PUT)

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
      method: 'PUT',
      url: '/api/whisper/tasks/{id}/',
      data: {}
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
    const res = await fetch('/api/whisper/tasks/{id}/', {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({})
    });
    const data = await res.json();
    console.log(data); // { code, message, data }
  } catch (e) {
    console.error(e);
  }
}
callApi();
```

### whisper_tasks_download_subtitle_retrieve (GET)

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
      url: '/api/whisper/tasks/{id}/download_subtitle/',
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
    const res = await fetch('/api/whisper/tasks/{id}/download_subtitle/', {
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

### whisper_tasks_status_retrieve (GET)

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
      url: '/api/whisper/tasks/{id}/status/',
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
    const res = await fetch('/api/whisper/tasks/{id}/status/', {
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

