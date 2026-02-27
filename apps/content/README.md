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
