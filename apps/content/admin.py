from django.contrib import admin

from apps.common.admin import BaseAuditAdmin

from .models import Article, Category, File, Tag


@admin.register(Category)
class CategoryAdmin(BaseAuditAdmin):
    list_display = ('name', 'slug', 'updated_time')
    list_select_related = ('updated_by',)
    search_fields = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Tag)
class TagAdmin(BaseAuditAdmin):
    list_display = ('name', 'created_time', 'updated_time')
    list_select_related = ('created_by', 'updated_by')
    search_fields = ('name',)

@admin.register(Article)
class ArticleAdmin(BaseAuditAdmin):
    list_display = ('title', 'status', 'author', 'created_time', 'updated_time')
    list_select_related = ('author', 'category', 'created_by', 'updated_by')
    search_fields = ('title', 'summary')
    list_filter = ('status', 'category', 'tags')
    prepopulated_fields = {'slug': ('title',)}
    filter_horizontal = ('tags',)

@admin.register(File)
class FileAdmin(BaseAuditAdmin):
    list_display = ('name', 'size', 'mime_type', 'uploader', 'created_time')
    list_select_related = ('uploader', 'created_by')
    search_fields = ('name', 'mime_type')
    list_filter = ('mime_type',)
