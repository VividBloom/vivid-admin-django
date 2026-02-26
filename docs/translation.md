# Translation Module (翻译模块)

## 1. 应用概述 (Overview)
Translation 模块是一个基于本地大语言模型 (Local LLM) 的高性能翻译系统，旨在替代传统的云端翻译 API。它提供了完整的文本翻译解决方案，支持多语言互译、术语管理、批量处理和异步任务执行。

### 核心功能 (Features)
- **多模式翻译**: 支持同步实时翻译和异步任务队列翻译。
- **本地 LLM 集成**: 无缝对接 Ollama 或 vLLM，支持 LLaMA 3, Qwen 等模型。
- **术语管理 (Glossary)**: 支持自定义术语库，确保特定领域术语翻译的准确性和一致性。
- **智能缓存**: 基于内容的数据库缓存机制，避免重复翻译，显著提升响应速度。
- **批量处理**: 支持高并发的批量文本翻译请求。
- **质量评估**: 内置 BLEU 评分机制 (实验性)，用于评估翻译质量。

## 2. 技术栈与架构 (Tech Stack & Architecture)

### 技术栈
- **框架**: Django, Django REST Framework
- **异步队列**: Celery, Redis
- **LLM 运行时**: Ollama (推荐), vLLM
- **数据库**: PostgreSQL 

### 架构说明
系统采用分层架构：
1.  **API Layer**: 接收 RESTful 请求，进行参数校验和权限控制。
2.  **Service Layer**: 封装核心翻译逻辑，处理文本预处理、Prompt 构建、缓存查找。
3.  **Task Layer (Celery)**: 处理耗时较长的异步翻译任务和批量任务。
4.  **Provider Layer**: 适配不同的 LLM 后端 (Ollama, vLLM)。

## 3. 安装与配置 (Installation)

### 前置要求
- Python 3.10+
- Redis (用于 Celery Broker)
- Ollama (或其他 LLM 服务)

### 配置步骤
1.  **启动 Ollama 服务**:
    ```bash
    ollama serve
    ollama pull qwen:7b  # 下载推荐模型
    ```

2.  **配置 LLM**:
    通过 Admin 后台或 API 创建 `LLMConfig` 记录：
    - Name: `default`
    - Provider: `ollama`
    - Base URL: `http://localhost:11434/v1`
    - Model Name: `qwen:7b`

3.  **启动 Celery Worker**:
    ```bash
    celery -A vivid_admin worker -l info -P pool -Q translation
    ```

## 4. API 接口说明 (API Reference)

### 4.1 文本翻译 (Translate Text)
提交单段文本进行翻译。

- **URL**: `/api/translation/tasks/text/`
- **Method**: `POST`
- **Auth**: Bearer Token

#### 请求参数
| 参数名 | 类型 | 必填 | 说明 |
| :--- | :--- | :--- | :--- |
| `text` | string | 是 | 待翻译文本 |
| `source_lang` | string | 否 | 源语言代码 (默认 'auto') |
| `target_lang` | string | 否 | 目标语言代码 (默认 'en') |
| `async_mode` | boolean | 否 | 是否异步执行 (默认 false) |
| `model` | string | 否 | 指定使用的 LLM 配置名称 |

#### 响应示例 (同步)
```json
{
    "original_text": "你好，世界",
    "translated_text": "Hello, World",
    "source_lang": "zh",
    "target_lang": "en"
}
```

#### 响应示例 (异步)
```json
{
    "task_id": "uuid-string",
    "status": "pending",
    "message": "Translation task created successfully."
}
```

### 4.2 批量翻译 (Batch Translate)
- **URL**: `/api/translation/tasks/batch/`
- **Method**: `POST`

#### 请求参数
```json
{
    "texts": ["文本1", "文本2"],
    "source_lang": "auto",
    "target_lang": "en"
}
```

### 4.3 管理术语 (Manage Glossary)
- **URL**: `/api/translation/glossary/`
- **Method**: `GET` / `POST`

#### 创建术语示例
```json
{
    "source_term": "Celery",
    "target_term": "Celery",
    "source_lang": "en",
    "target_lang": "zh",
    "domain": "tech"
}
```

## 5. 典型使用场景 (Usage Scenarios)

### 场景一：异步翻译长文本
```python
import requests

url = "http://localhost:8000/api/translation/tasks/text/"
headers = {"Authorization": "Bearer YOUR_TOKEN"}
data = {
    "text": "Very long text...",
    "target_lang": "zh",
    "async_mode": True
}

response = requests.post(url, json=data, headers=headers)
task_id = response.json().get("task_id")

# 轮询查询状态
status_url = f"http://localhost:8000/api/translation/tasks/{task_id}/"
while True:
    res = requests.get(status_url, headers=headers)
    if res.json()['status'] == 'completed':
        print(res.json()['target_text'])
        break
```

## 6. 贡献指南 (Contribution)
欢迎提交 PR 改进 Prompt 模板或增加新的 LLM Provider 适配。
- 提交代码前请确保运行测试：`pytest modules/translation/tests.py`
- 新增功能需同步更新 `README.md`。

## 7. 更新日志 (Changelog)
- **v1.1**: 集成 Celery 异步任务队列，支持 Redis Broker。
- **v1.0**: 初始版本，支持 Ollama 同步翻译。
