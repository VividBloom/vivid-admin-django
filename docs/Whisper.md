# Whisper Module (语音转写模块)

## 1. 应用概述 (Overview)
Whisper 模块是一个基于 Whisper 开源模型的智能语音转写与字幕生成系统。它能够自动提取视频中的音频，进行高精度的语音识别，并生成多语言字幕文件（支持双语对照）。

### 核心功能 (Features)
- **视频转写**: 支持上传多种格式视频 (MP4, AVI, MKV 等)，自动提取音频并转写为文本。
- **多语言支持**: 基于 Whisper 模型，支持 99 种语言的自动识别与转写。
- **智能翻译**: 自动将外语字幕翻译为中文，生成中英双语对照字幕 (.srt)。
- **字幕生成**: 提供原始语言字幕、翻译后字幕及双语字幕下载。
- **异步处理**: 集成 Celery 任务队列，支持后台处理长视频，避免请求超时。
- **进度追踪**: 实时查询任务处理状态和进度。

## 2. 技术栈与架构 (Tech Stack & Architecture)

### 技术栈
- **核心模型**: OpenAI Whisper (Local)
- **媒体处理**: FFmpeg (音频提取与格式转换)
- **Web 框架**: Django REST Framework
- **任务队列**: Celery + Redis
- **存储**: 本地文件系统 (Media/Output 目录)

### 架构说明
1.  **Upload Handler**: 接收视频文件，校验格式与大小 (最大 500MB)。
2.  **Task Scheduler**: 创建数据库记录，将任务推送到 Celery 队列。
3.  **Worker Node**: 
    - 使用 FFmpeg 提取音频。
    - 调用 Whisper 模型进行转写。
    - 调用 Translation Service 进行字幕翻译。
    - 生成 SRT 文件。
4.  **Result API**: 提供状态查询与文件下载接口。

## 3. 安装与配置 (Installation)

### 前置要求
- Python 3.10+
- FFmpeg (必须安装并添加到 PATH)
- Redis

### 配置步骤
1.  **安装依赖**:
    ```bash
    pip install openai-whisper ffmpeg-python
    ```

2.  **安装 FFmpeg**:
    - Windows: 下载编译好的二进制文件并配置环境变量。
    - Linux: `sudo apt install ffmpeg`

3.  **配置存储路径**:
    确保 `MEDIA_ROOT` 和输出目录存在且可写：
    - `media/whisper/videos/`
    - `output/whisper/subtitles/`

4.  **启动 Worker**:
    ```bash
    celery -A vivid_admin worker -l info -P pool -Q whisper
    ```

## 4. API 接口说明 (API Reference)

### 4.1 获取支持语言 (Supported Languages)
- **URL**: `/api/whisper/tasks/languages/`
- **Method**: `GET`
- **Auth**: None

#### 响应示例
```json
[
    {"code": "en", "name": "English"},
    {"code": "zh", "name": "Chinese"}
]
```

### 4.2 上传视频 (Upload Video)
- **URL**: `/api/whisper/tasks/upload/`
- **Method**: `POST`
- **Content-Type**: `multipart/form-data`

#### 请求参数
| 参数名 | 类型 | 必填 | 说明 |
| :--- | :--- | :--- | :--- |
| `video_file` | file | 是 | 视频文件 (mp4, avi, mov, mkv, webm), Max 500MB |
| `language` | string | 否 | 目标语言代码 (默认 'auto') |

#### 响应示例
```json
{
    "id": "uuid-string",
    "status": "pending",
    "original_filename": "video.mp4",
    "created_at": "2024-01-01T12:00:00Z"
}
```

### 4.3 查询任务状态 (Check Status)
- **URL**: `/api/whisper/tasks/{id}/`
- **Method**: `GET`

#### 响应示例
```json
{
    "id": "uuid-string",
    "status": "completed",
    "progress": 100,
    "duration": 120.5,
    "detected_language": "en",
    "subtitle_cn_path": "/path/to/cn.srt",
    "subtitle_en_path": "/path/to/en.srt",
    "subtitle_bilingual_path": "/path/to/bi.srt"
}
```

### 4.4 下载字幕 (Download Subtitles)
- **URL**: `/api/whisper/tasks/download/{filename}`
- **Method**: `GET`
- **Note**: `filename` 通常为 `{task_id}_bi.srt` 等。

## 5. 典型使用场景 (Usage Scenarios)

### 场景一：上传视频并获取双语字幕
```python
import requests
import time

base_url = "http://localhost:8000/api/whisper/tasks"

# 1. 上传视频
files = {'video_file': open('meeting.mp4', 'rb')}
data = {'language': 'zh'}
res = requests.post(f"{base_url}/upload/", files=files, data=data)
task_id = res.json()['id']

# 2. 轮询状态
while True:
    status_res = requests.get(f"{base_url}/{task_id}/")
    status_data = status_res.json()
    print(f"Status: {status_data['status']}, Progress: {status_data['progress']}%")
    
    if status_data['status'] == 'completed':
        # 3. 下载字幕
        download_url = f"{base_url}/download/{task_id}_bi.srt" # 假设文件名格式
        # 注意：实际下载链接可能需要根据后端逻辑拼接或从响应中获取
        break
    elif status_data['status'] == 'failed':
        print("Error:", status_data['error_message'])
        break
    time.sleep(2)
```

## 6. 贡献指南 (Contribution)
- 欢迎优化字幕切分算法。
- 提交 PR 前请运行测试：`pytest modules/whisper/tests.py`

## 7. 更新日志 (Changelog)
- **v1.1**: 集成 Celery 异步处理，支持断点续传 (计划中)。
- **v1.0**: 基础版本，支持视频上传与同步/异步转写。
