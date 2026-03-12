# Bilibili Downloader App

## 1. 功能概述
本应用提供对 Bilibili 视频的高性能下载功能，核心特性包括：
- **Wbi 签名自动计算**：自动处理 Bilibili 最新的 API 签名验证机制。
- **多清晰度支持**：优先获取 DASH 格式的高画质（1080p/720p）视频流。
- **并发分片下载**：使用多线程分片下载策略（默认 5 线程），支持断点续传。
- **自动合并**：下载完成后自动使用 FFmpeg 合并音频和视频流。
- **合规性控制**：内置 1MB/s 限速与随机 User-Agent 伪装。
- **任务管理**：通过数据库模型记录下载任务状态与进度。

## 2. API 清单

本应用提供 RESTful API 用于获取 Bilibili 视频下载链接。

### 2.1 获取下载链接

- **接口地址**: `POST /api/download/bilibili/`
- **功能**: 解析 Bilibili 视频链接，返回高清下载地址。支持单视频和合集。
- **权限**: 公开 (Public)
- **频率限制**: 同一 IP 10 次/分钟

**请求示例**:

```json
POST /api/download/bilibili/
Content-Type: application/json

{
    "url": "https://www.bilibili.com/video/BV1xx411c7mD"
}
```

**响应示例 (单视频)**:

```json
{
    "type": "single",
    "title": "视频标题",
    "download_url": "https://xy123.m4s?..."
}
```

**响应示例 (合集)**:

```json
{
    "type": "collection",
    "title": "合集标题",
    "total": 5,
    "list": [
        {
            "page": 1,
            "title": "第一集",
            "duration": 360,
            "download_url": "https://..."
        },
        ...
    ]
}
```

**错误响应**:

- `400 Bad Request`: URL 非法
- `429 Too Many Requests`: 请求过于频繁
- `302 Found`: 需要登录（自动跳转）

### 2.2 登录流程

为了获取 1080P+ 高清画质，需要 Bilibili 登录状态。

1. 当请求 `/api/download/bilibili/` 时，如果服务器端未检测到有效 Session Cookie，会返回 `302 Found`。
2. `Location` 头指向 Bilibili 官方登录页，并携带 `callback` 参数。
3. 用户在 Bilibili 完成登录后，会自动重定向回 `/api/download/bilibili/callback/`。
4. 后端通过 OAuth code 换取 Cookie (SESSDATA) 并存入 Session。
5. 系统自动重定向回原始请求，继续解析视频链接。

注意：下载链接仅供临时预览，后端不存储视频文件。

### 2.3 Postman 集合

项目根目录下提供了 `bilibili_api_postman_collection.json` 文件，可直接导入 Postman 进行接口测试。

## 3. 使用案例 (Command Line)

### 3.1 命令行下载
使用 `download_bilibili` 管理命令进行下载。

**命令格式**：
```bash
python manage.py download_bilibili <BVID> [options]
```

**参数说明**：
- `bvid`: 视频 BV 号 (例如 BV11XhozwEja)
- `--sess-data`: (可选) SESSDATA Cookie，用于获取更高画质
- `--output`: (可选) 输出目录，默认为 `media/downloads`

**示例**：
```bash
# 基础下载
python manage.py download_bilibili BV11XhozwEja

# 指定输出目录并提供 Cookie
python manage.py download_bilibili BV11XhozwEja --output d:\videos --sess-data "YOUR_SESSDATA_HERE"
```

**输出样例**：
```text
Starting download for BV11XhozwEja...
Video progress: 2097152/45000000
Audio progress: 1048576/5000000
...
Successfully downloaded to: d:\videos\VideoTitle_BV11XhozwEja.mp4
```

## 4. 环境依赖
- **Python Packages**:
  - `requests`: 用于网络请求
  - `django`: Web 框架
- **System Dependencies**:
  - `ffmpeg`: 必须安装并添加到系统 PATH 环境变量中，用于合并音视频流。
  - **Operating System**: Windows / macOS / Linux

## 5. 测试指引
本应用包含完整的单元测试，覆盖了 Wbi 签名、下载逻辑与异常处理。

**运行测试**：
```bash
python manage.py test apps.downloader
```

**测试范围**：
- `WbiSignerTests`: 验证签名算法正确性。
- `DownloaderServiceTests`: 模拟成功下载、网络失败、分片重试等场景。
- `BilibiliAPITests`: 验证 API 请求参数构造与响应解析。

## 6. 更新日志
- **v1.0.0 (2026-03-01)**
  - 初始版本发布
  - 实现 Wbi 签名与 Dash 流解析
  - 实现多线程分片下载与断点续传
  - 集成 FFmpeg 合并功能


## 前端调用示例

### 2.1 获取下载链接 (POST)

#### 前端调用示例

```javascript
/**
 * 接口名称: 2.1 获取下载链接
 * 目标URL: /api/download/bilibili/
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
    url: '/api/download/bilibili/',
    // headers: { Authorization: 'Bearer <YOUR_TOKEN>' }, // 如果需要 JWT 认证
    data: {
        // 在此填写请求参数...
    }
};

// 执行请求
async function executeRequest() {
    try {
        console.log(`Sending POST request to /api/download/bilibili/...`);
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

## 前端调用示例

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

