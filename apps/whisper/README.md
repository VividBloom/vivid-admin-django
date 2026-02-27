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
