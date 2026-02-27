# Common App

## 1. 功能概述

`common` 应用为整个项目提供基础的通用组件与实用工具，核心功能包括：

*   **审计模型基类 (`BaseAuditModel`)**：提供 `created_time`, `updated_time`, `created_by`, `updated_by` 字段，并通过中间件自动记录操作人。
*   **异常处理**：统一的 DRF 异常处理类。
*   **上下文管理**：提供请求上下文的获取与管理。
*   **中间件**：包含用于获取当前请求用户的中间件。

## 2. API 清单

本应用主要提供代码层面的基类与工具，不直接暴露 RESTful API 接口。

## 3. 使用案例

### 继承 BaseAuditModel

在其他 app 的 `models.py` 中使用：

```python
from django.db import models
from apps.common.models import BaseAuditModel

class MyModel(BaseAuditModel):
    name = models.CharField(max_length=100)
    
    # 自动包含 created_time, updated_time, created_by, updated_by
```

### 数据库迁移

当继承 `BaseAuditModel` 的模型进行迁移时，会自动创建对应的审计字段。

## 4. 环境依赖

*   Python 3.8+
*   Django 4.2+
*   djangorestframework

## 5. 测试指引

运行单元测试：

```bash
python manage.py test apps.common
```

## 6. 更新日志

| 版本 | 日期 | 说明 |
| :--- | :--- | :--- |
| v1.0.0 | 2023-10-01 | 初始版本，包含 BaseAuditModel 与基础中间件 |
