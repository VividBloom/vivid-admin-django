# Django Admin 性能优化报告

## 问题描述

用户反馈以下 Admin 页面访问缓慢且消耗大量 CPU 资源：
1.  `http://127.0.0.1:8000/admin/content/file/`
2.  `http://127.0.0.1:8000/admin/content/article/`
3.  `http://127.0.0.1:8000/admin/rbac/menu/`
4.  `http://127.0.0.1:8000/admin/users/role/` (Group Admin)

## 原因分析

经过代码审查，发现主要原因是 Django Admin 在渲染列表页面时，对于关联字段（ForeignKey, OneToOneField）产生了大量的 N+1 查询。

### 具体发现

1.  **ArticleAdmin (`apps/content/admin.py`)**:
    *   `list_display` 包含 `author` (User) 和 `category` (Category)。
    *   每一行数据都会触发额外的 SQL 查询来获取作者和分类信息。
    *   此外，继承自 `BaseAuditModel` 的 `created_by` 和 `updated_by` 也会导致查询。

2.  **FileAdmin (`apps/content/admin.py`)**:
    *   `list_display` 包含 `uploader` (User)。
    *   每一行数据都会触发额外的 SQL 查询来获取上传者信息。

3.  **RoleAdmin (`apps/auth/admin.py`)**:
    *   这是对 Django 内置 `Group` 模型的扩展。
    *   `list_display` 调用了 `get_description` 和 `get_parent` 方法，这两个方法都访问了 `obj.profile` (OneToOneField)。
    *   每一行数据都会查询 `auth_roleprofile` 表，并且如果存在父级角色，还会查询父级 `auth_group` 表。

4.  **MenuAdmin (`apps/auth/admin.py`)**:
    *   `list_display` 包含 `parent` (Menu) 和 `permission` (Permission)。
    *   每一行数据都会查询父级菜单和关联权限。
    *   树形结构的递归查询在数据量大时尤为严重。

## 修复方案

使用 Django `ModelAdmin` 提供的 `list_select_related` 属性和重写 `get_queryset` 方法来优化数据库查询，使用 SQL `JOIN` 一次性获取所有关联数据。

### 1. `apps/content/admin.py`

*   **ArticleAdmin**: 添加 `list_select_related = ('author', 'category', 'created_by', 'updated_by')`
*   **FileAdmin**: 添加 `list_select_related = ('uploader', 'created_by', 'updated_by')`
*   **CategoryAdmin**: 添加 `list_select_related = ('created_by', 'updated_by')`
*   **TagAdmin**: 添加 `list_select_related = ('created_by', 'updated_by')`

### 2. `apps/auth/admin.py`

*   **RoleAdmin**: 重写 `get_queryset` 方法，添加 `select_related('profile', 'profile__parent')`。
*   **MenuAdmin**: 添加 `list_select_related = ('parent', 'permission', 'created_by', 'updated_by')`。

## 验证方法

修复后，使用 `django-debug-toolbar` (如果安装) 或查看 SQL 日志，确认列表页面的查询数量从 O(N) 降低到 O(1) (通常是 1-3 条查询)。

## 实施记录

- [x] 创建优化文档
- [x] 优化 `apps/content/admin.py`
- [x] 优化 `apps/auth/admin.py`
- [x] 优化 `apps/users/admin.py` (同步 Auth 应用的 RoleAdmin 逻辑并解决 N+1 问题)
- [x] 优化 `apps/system/admin.py` (Config, Dict, DictItem, OperationLog 添加 list_select_related)
- [x] 优化 API ViewSets (`apps/users/views.py`, `apps/content/views.py`, `apps/auth/views.py`, `apps/system/views.py`) 添加 prefetch_related/select_related
