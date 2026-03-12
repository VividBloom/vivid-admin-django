# 图片去水印 API 文档

## 1. 入口与鉴权

- API Base: `/api/v1/unwatermark/`
- 鉴权: 与全站一致（JWT Bearer 或 Session）
- Swagger UI: `/api/docs/`
- OpenAPI Schema: `/api/schema/`

## 2. REST 资源

### 2.1 创建去水印任务

`POST /api/v1/unwatermark/tasks/`

- Content-Type: `multipart/form-data`
- 字段:
  - `input_image` (file, required): 输入图片（JPG/PNG/WebP，≤10MB）
  - `mode` (string, optional): `sync` | `async`，默认 `async`
  - `algorithm` (string, optional): `auto` | `corner_logo` | `text` | `full_scene`，默认 `auto`

响应：

- `201 Created`（同步模式）：直接返回任务对象（状态通常为 `completed`）
- `202 Accepted`（异步模式）：返回任务对象（状态为 `pending/processing`），后台由 Celery 处理
- `400 Bad Request`：格式/大小不合法
- `401/403`：未认证或无权限

### 2.2 查询任务列表（分页）

`GET /api/v1/unwatermark/tasks/`

- 默认分页：PageNumberPagination
- 仅返回当前用户自己的任务（管理员可见全部）

### 2.3 查询任务详情

`GET /api/v1/unwatermark/tasks/{id}/`

### 2.4 下载去水印结果

`GET /api/v1/unwatermark/tasks/{id}/download/`

- `200 OK`：返回图片文件（`FileResponse`）
- `409 Conflict`：任务未完成或暂无输出文件
- `404 Not Found`：无权限或任务不存在

### 2.5 取消任务

`POST /api/v1/unwatermark/tasks/{id}/cancel/`

- `200 OK`：已取消（或已是取消状态）
- `409 Conflict`：任务已完成无法取消

### 2.6 队列状态（管理接口）

`GET /api/v1/unwatermark/tasks/queue/`

- 管理员可用，用于查看 Celery worker 的活跃队列信息与 worker 在线情况

## 3. 响应结构约定

JSON 响应使用项目统一格式（`CustomJSONRenderer`）：

- `code`: HTTP 状态码
- `msg`: 文本信息
- `data`: 业务数据（分页结果在 `data.results`）

