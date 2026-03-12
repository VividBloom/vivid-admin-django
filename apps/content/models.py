
from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.common.models import BaseAuditModel


class Category(BaseAuditModel):
    """文章分类"""
    name = models.CharField(_('名称'), max_length=50, unique=True)
    slug = models.SlugField(_('Slug'), unique=True)
    description = models.CharField(_('描述'), max_length=200, blank=True)
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='children', verbose_name=_('父级'))
    # created_at/updated_at removed, inherited from BaseAuditModel

    class Meta:
        verbose_name = _('文章分类')
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.name

class Tag(BaseAuditModel):
    """标签"""
    name = models.CharField(_('名称'), max_length=50, unique=True)
    # created_at removed, inherited from BaseAuditModel

    class Meta:
        verbose_name = _('标签')
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.name

class Article(BaseAuditModel):
    """文章"""
    STATUS_CHOICES = (
        ('draft', _('草稿')),
        ('published', _('发布')),
    )
    title = models.CharField(_('标题'), max_length=200)
    slug = models.SlugField(_('Slug'), unique=True)
    summary = models.CharField(_('摘要'), max_length=500, blank=True)
    content = models.TextField(_('内容'))
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name=_('作者'))
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='articles', verbose_name=_('分类'))
    tags = models.ManyToManyField(Tag, blank=True, related_name='articles', verbose_name=_('标签'))
    cover = models.ImageField(_('封面'), upload_to='covers/', blank=True, null=True)
    status = models.CharField(_('状态'), max_length=20, choices=STATUS_CHOICES, default='draft')
    views = models.IntegerField(_('浏览量'), default=0)
    published_at = models.DateTimeField(_('发布时间'), null=True, blank=True)
    # created_at/updated_at removed, inherited from BaseAuditModel

    class Meta:
        verbose_name = _('文章')
        verbose_name_plural = verbose_name
        ordering = ['-created_time']

    def __str__(self):
        return self.title

class File(BaseAuditModel):
    """文件管理"""
    file = models.FileField(_('文件'), upload_to='uploads/%Y/%m/%d/')
    name = models.CharField(_('文件名'), max_length=200)
    size = models.IntegerField(_('大小(Byte)'))
    mime_type = models.CharField(_('MIME类型'), max_length=100)
    uploader = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, verbose_name=_('上传者'))
    # created_at removed, inherited from BaseAuditModel

    class Meta:
        verbose_name = _('文件')
        verbose_name_plural = verbose_name
        ordering = ['-created_time']

    def __str__(self):
        return self.name
