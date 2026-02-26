# Whisper 应用开发与性能优化记录

## 1. Whisper 应用开发

### 1.1 功能实现
- **视频转写**: 使用 OpenAI Whisper 模型将上传的视频文件转写为文本。
- **多语言支持**: 支持自动检测语言，并可选择目标语言。
- **智能翻译**: 自动将非英语视频翻译为英文字幕。
- **字幕生成**: 生成 SRT 格式字幕文件。
- **异步处理**: 使用 Celery + Redis 实现任务异步处理，避免阻塞主线程。
- **进度追踪**: 提供 API 查询任务状态 (pending, processing, completed, failed)。

### 1.2 核心模块
- **Models**: `TranscriptionTask` 记录任务状态、文件路径、转写结果。
- **Tasks**: `transcribe_video_task` 执行实际的 Whisper 转写逻辑。
- **Views**: `TranscriptionTaskViewSet` 提供创建任务、查询状态、下载字幕的 API。
- **Admin**: `TranscriptionTaskAdmin` 提供后台管理界面。

### 1.3 技术栈
- Django REST Framework
- Celery
- Redis
- OpenAI Whisper
- FFmpeg (需系统安装)

## 2. 性能优化与修复记录

### 2.1 Admin N+1 查询优化
针对 `/admin/content/file/`, `/admin/content/article/`, `/admin/rbac/menu/`, `/admin/users/role/` 等接口访问慢的问题，进行了以下修复：

- **FileAdmin / ArticleAdmin**: 添加 `list_select_related` 减少数据库查询次数。
- **MenuAdmin / RoleAdmin**: 使用 `list_select_related` 和 `get_queryset` 优化外键关联查询。
- **System Admin**: 对 `DictItemAdmin`, `ConfigAdmin` 等添加 `list_select_related`。

### 2.2 API 性能优化
- **ViewSets**: 在 `get_queryset` 中使用 `select_related` 和 `prefetch_related` 预加载关联数据。
- **Pagination Warning**: 修复了 ViewSet 缺少 `order_by` 导致的分页警告 (UnorderedObjectListWarning)。

### 2.3 依赖更新
- 添加了 `openai-whisper`, `ffmpeg-python`, `celery`, `redis`, `eventlet` 等依赖。

## 3. 部署说明
- 需确保 Redis 服务运行。
- 需启动 Celery Worker: `celery -A config worker -l info -P eventlet` (Windows) 或 `celery -A config worker -l info` (Linux)。
- 需确保系统安装了 FFmpeg 并配置在 PATH 中。
