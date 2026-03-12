# Content App

## 1. 功能概述

`content` 应用负责系统的内容管理功能，包括：

*   **文章管理**：支持文章的增删改查、发布状态管理、封面图上传。
*   **分类管理**：支持多级文章分类。
*   **标签管理**：支持文章标签的创建与关联。
*   **文件管理**：提供通用的文件上传、存储与管理功能，记录文件元数据（大小、类型、上传者）。

## 2. API 清单

### 文章模块

| 接口名称 | URL | 方法 | 请求格式 | 响应格式 | 权限要求 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 文章列表 | `/api/content/articles/` | GET | - | JSON | IsAuthenticatedOrReadOnly |
| 创建文章 | `/api/content/articles/` | POST | JSON | JSON | IsAuthenticatedOrReadOnly |
| 文章详情 | `/api/content/articles/{id}/` | GET | - | JSON | IsAuthenticatedOrReadOnly |
| 更新文章 | `/api/content/articles/{id}/` | PUT/PATCH | JSON | JSON | IsAuthenticatedOrReadOnly |
| 删除文章 | `/api/content/articles/{id}/` | DELETE | - | - | IsAuthenticatedOrReadOnly |

### 分类模块

| 接口名称 | URL | 方法 | 请求格式 | 响应格式 | 权限要求 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 分类列表 | `/api/content/categories/` | GET | - | JSON | IsAuthenticatedOrReadOnly |
| 创建分类 | `/api/content/categories/` | POST | JSON | JSON | IsAuthenticatedOrReadOnly |
| 分类详情 | `/api/content/categories/{id}/` | GET | - | JSON | IsAuthenticatedOrReadOnly |
| 更新分类 | `/api/content/categories/{id}/` | PUT/PATCH | JSON | JSON | IsAuthenticatedOrReadOnly |
| 删除分类 | `/api/content/categories/{id}/` | DELETE | - | - | IsAuthenticatedOrReadOnly |

### 标签模块

| 接口名称 | URL | 方法 | 请求格式 | 响应格式 | 权限要求 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 标签列表 | `/api/content/tags/` | GET | - | JSON | IsAuthenticatedOrReadOnly |
| 创建标签 | `/api/content/tags/` | POST | JSON | JSON | IsAuthenticatedOrReadOnly |

### 文件模块

| 接口名称 | URL | 方法 | 请求格式 | 响应格式 | 权限要求 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 文件列表 | `/api/content/files/` | GET | - | JSON | IsAuthenticated |
| 上传文件 | `/api/content/files/` | POST | Multipart | JSON | IsAuthenticated |
| 文件详情 | `/api/content/files/{id}/` | GET | - | JSON | IsAuthenticated |
| 删除文件 | `/api/content/files/{id}/` | DELETE | - | - | IsAuthenticated |

## 3. 使用案例

### 创建文章

**请求:**

```bash
curl -X POST http://localhost:8000/api/content/articles/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "My First Article",
    "slug": "my-first-article",
    "content": "This is the content...",
    "status": "published",
    "category": 1,
    "tags": [1, 2]
  }'
```

**响应:**

```json
{
  "id": 1,
  "title": "My First Article",
  "slug": "my-first-article",
  "status": "published",
  "author_name": "admin",
  "created_time": "2023-10-01T12:00:00Z"
}
```

### 上传文件

**请求:**

```bash
curl -X POST http://localhost:8000/api/content/files/ \
  -H "Authorization: Bearer <token>" \
  -F "file=@/path/to/image.jpg"
```

**响应:**

```json
{
  "id": 1,
  "name": "image.jpg",
  "file": "/media/uploads/2023/10/01/image.jpg",
  "size": 10240,
  "mime_type": "image/jpeg",
  "uploader_name": "admin"
}
```

## 4. 环境依赖

*   Python 3.8+
*   Django 4.2+
*   djangorestframework
*   django-filter
*   Pillow (用于图片处理)

## 5. 测试指引

运行单元测试：

```bash
python manage.py test apps.content
```

## 6. 更新日志

| 版本 | 日期 | 说明 |
| :--- | :--- | :--- |
| v1.0.0 | 2023-10-01 | 初始版本，包含文章、分类、标签与文件管理 |


## 前端调用示例

### 文章列表 (GET)

#### 前端调用示例

```javascript
/**
 * 接口名称: 文章列表
 * 目标URL: `/api/content/articles/`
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
    url: '`/api/content/articles/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    params: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending GET request to `/api/content/articles/`...`);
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


### 创建文章 (POST)

#### 前端调用示例

```javascript
/**
 * 接口名称: 创建文章
 * 目标URL: `/api/content/articles/`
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
    url: '`/api/content/articles/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    data: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending POST request to `/api/content/articles/`...`);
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


### 文章详情 (GET)

#### 前端调用示例

```javascript
/**
 * 接口名称: 文章详情
 * 目标URL: `/api/content/articles/{id}/`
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
    url: '`/api/content/articles/{id}/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    params: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending GET request to `/api/content/articles/{id}/`...`);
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


### 更新文章 (PUT)

#### 前端调用示例

```javascript
/**
 * 接口名称: 更新文章
 * 目标URL: `/api/content/articles/{id}/`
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
    url: '`/api/content/articles/{id}/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    data: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending PUT request to `/api/content/articles/{id}/`...`);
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


### 删除文章 (DELETE)

#### 前端调用示例

```javascript
/**
 * 接口名称: 删除文章
 * 目标URL: `/api/content/articles/{id}/`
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
    url: '`/api/content/articles/{id}/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    data: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending DELETE request to `/api/content/articles/{id}/`...`);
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


### 分类列表 (GET)

#### 前端调用示例

```javascript
/**
 * 接口名称: 分类列表
 * 目标URL: `/api/content/categories/`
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
    url: '`/api/content/categories/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    params: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending GET request to `/api/content/categories/`...`);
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


### 分类详情 (GET)

#### 前端调用示例

```javascript
/**
 * 接口名称: 分类详情
 * 目标URL: `/api/content/categories/{id}/`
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
    url: '`/api/content/categories/{id}/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    params: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending GET request to `/api/content/categories/{id}/`...`);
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


### 标签列表 (GET)

#### 前端调用示例

```javascript
/**
 * 接口名称: 标签列表
 * 目标URL: `/api/content/tags/`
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
    url: '`/api/content/tags/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    params: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending GET request to `/api/content/tags/`...`);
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


### 文件列表 (GET)

#### 前端调用示例

```javascript
/**
 * 接口名称: 文件列表
 * 目标URL: `/api/content/files/`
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
    url: '`/api/content/files/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    params: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending GET request to `/api/content/files/`...`);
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


### 文件详情 (GET)

#### 前端调用示例

```javascript
/**
 * 接口名称: 文件详情
 * 目标URL: `/api/content/files/{id}/`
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
    url: '`/api/content/files/{id}/`',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    params: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending GET request to `/api/content/files/{id}/`...`);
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
| content_articles_list | `/api/content/articles/` | `GET` | None |
| content_articles_create | `/api/content/articles/` | `POST` | None |
| content_articles_destroy | `/api/content/articles/{id}/` | `DELETE` | None |
| content_articles_retrieve | `/api/content/articles/{id}/` | `GET` | None |
| content_articles_partial_update | `/api/content/articles/{id}/` | `PATCH` | None |
| content_articles_update | `/api/content/articles/{id}/` | `PUT` | None |
| content_categories_list | `/api/content/categories/` | `GET` | None |
| content_categories_create | `/api/content/categories/` | `POST` | None |
| content_categories_destroy | `/api/content/categories/{id}/` | `DELETE` | None |
| content_categories_retrieve | `/api/content/categories/{id}/` | `GET` | None |
| content_categories_partial_update | `/api/content/categories/{id}/` | `PATCH` | None |
| content_categories_update | `/api/content/categories/{id}/` | `PUT` | None |
| content_files_list | `/api/content/files/` | `GET` | None |
| content_files_create | `/api/content/files/` | `POST` | None |
| content_files_destroy | `/api/content/files/{id}/` | `DELETE` | None |
| content_files_retrieve | `/api/content/files/{id}/` | `GET` | None |
| content_files_partial_update | `/api/content/files/{id}/` | `PATCH` | None |
| content_files_update | `/api/content/files/{id}/` | `PUT` | None |
| content_tags_list | `/api/content/tags/` | `GET` | None |
| content_tags_create | `/api/content/tags/` | `POST` | None |
| content_tags_destroy | `/api/content/tags/{id}/` | `DELETE` | None |
| content_tags_retrieve | `/api/content/tags/{id}/` | `GET` | None |
| content_tags_partial_update | `/api/content/tags/{id}/` | `PATCH` | None |
| content_tags_update | `/api/content/tags/{id}/` | `PUT` | None |

## 前端调用示例

### content_articles_list (GET)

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
      url: '/api/content/articles/',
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
    const res = await fetch('/api/content/articles/', {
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

### content_articles_create (POST)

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
      url: '/api/content/articles/',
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
    const res = await fetch('/api/content/articles/', {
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

### content_articles_destroy (DELETE)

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
      url: '/api/content/articles/{id}/',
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
    const res = await fetch('/api/content/articles/{id}/', {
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

### content_articles_retrieve (GET)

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
      url: '/api/content/articles/{id}/',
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
    const res = await fetch('/api/content/articles/{id}/', {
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

### content_articles_partial_update (PATCH)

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
      url: '/api/content/articles/{id}/',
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
    const res = await fetch('/api/content/articles/{id}/', {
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

### content_articles_update (PUT)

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
      url: '/api/content/articles/{id}/',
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
    const res = await fetch('/api/content/articles/{id}/', {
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

### content_categories_list (GET)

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
      url: '/api/content/categories/',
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
    const res = await fetch('/api/content/categories/', {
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

### content_categories_create (POST)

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
      url: '/api/content/categories/',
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
    const res = await fetch('/api/content/categories/', {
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

### content_categories_destroy (DELETE)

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
      url: '/api/content/categories/{id}/',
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
    const res = await fetch('/api/content/categories/{id}/', {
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

### content_categories_retrieve (GET)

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
      url: '/api/content/categories/{id}/',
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
    const res = await fetch('/api/content/categories/{id}/', {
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

### content_categories_partial_update (PATCH)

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
      url: '/api/content/categories/{id}/',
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
    const res = await fetch('/api/content/categories/{id}/', {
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

### content_categories_update (PUT)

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
      url: '/api/content/categories/{id}/',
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
    const res = await fetch('/api/content/categories/{id}/', {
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

### content_files_list (GET)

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
      url: '/api/content/files/',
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
    const res = await fetch('/api/content/files/', {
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

### content_files_create (POST)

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
      url: '/api/content/files/',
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
    const res = await fetch('/api/content/files/', {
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

### content_files_destroy (DELETE)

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
      url: '/api/content/files/{id}/',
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
    const res = await fetch('/api/content/files/{id}/', {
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

### content_files_retrieve (GET)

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
      url: '/api/content/files/{id}/',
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
    const res = await fetch('/api/content/files/{id}/', {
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

### content_files_partial_update (PATCH)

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
      url: '/api/content/files/{id}/',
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
    const res = await fetch('/api/content/files/{id}/', {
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

### content_files_update (PUT)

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
      url: '/api/content/files/{id}/',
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
    const res = await fetch('/api/content/files/{id}/', {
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

### content_tags_list (GET)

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
      url: '/api/content/tags/',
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
    const res = await fetch('/api/content/tags/', {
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

### content_tags_create (POST)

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
      url: '/api/content/tags/',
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
    const res = await fetch('/api/content/tags/', {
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

### content_tags_destroy (DELETE)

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
      url: '/api/content/tags/{id}/',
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
    const res = await fetch('/api/content/tags/{id}/', {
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

### content_tags_retrieve (GET)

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
      url: '/api/content/tags/{id}/',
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
    const res = await fetch('/api/content/tags/{id}/', {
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

### content_tags_partial_update (PATCH)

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
      url: '/api/content/tags/{id}/',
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
    const res = await fetch('/api/content/tags/{id}/', {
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

### content_tags_update (PUT)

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
      url: '/api/content/tags/{id}/',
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
    const res = await fetch('/api/content/tags/{id}/', {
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

