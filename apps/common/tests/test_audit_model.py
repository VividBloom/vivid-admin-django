
import time

import pytest
from django.contrib.auth import get_user_model
from django.utils import timezone

from apps.common.context import clear_current_user, set_current_user
from apps.content.models import Tag

User = get_user_model()

@pytest.mark.django_db
class TestAuditModel:
    def setup_method(self):
        clear_current_user()
        # Ensure default admin exists (ID=1) as expected by default values
        if not User.objects.filter(pk=1).exists():
            User.objects.create_superuser(pk=1, username='admin', password='password')

    def teardown_method(self):
        clear_current_user()

    def test_create_with_user(self):
        """验证使用当前用户创建对象时，审计字段正确填充"""
        user = User.objects.create_user(username='testuser', password='password')
        set_current_user(user)
        
        tag = Tag.objects.create(name='Test Tag')
        
        assert tag.created_by == user
        assert tag.updated_by == user
        assert tag.created_time is not None
        assert tag.updated_time is not None

    def test_create_without_user(self):
        """验证没有当前用户时，审计字段使用默认值 (ID=1)"""
        tag = Tag.objects.create(name='Default Tag')
        
        assert tag.created_by.pk == 1
        assert tag.updated_by.pk == 1

    def test_update_with_user(self):
        """验证更新对象时，updated_by和updated_time自动更新"""
        user1 = User.objects.create_user(username='user1', password='password')
        user2 = User.objects.create_user(username='user2', password='password')
        
        set_current_user(user1)
        tag = Tag.objects.create(name='Update Tag')
        original_updated_time = tag.updated_time
        
        # Ensure some time passes
        time.sleep(0.1)
        
        set_current_user(user2)
        tag.name = 'Updated Tag Name'
        tag.save()
        
        assert tag.created_by == user1  # Created by should not change
        assert tag.updated_by == user2  # Updated by should change
        assert tag.updated_time > original_updated_time

    def test_bulk_create(self):
        """
        验证批量创建时，审计字段使用默认值
        注意: bulk_create 不会调用 save() 方法，所以不会触发 BaseAuditModel.save 中的逻辑
        因此，它会使用数据库层面的默认值 (default=1)
        """
        tags = [Tag(name=f'Bulk Tag {i}') for i in range(3)]
        Tag.objects.bulk_create(tags)
        
        created_tags = Tag.objects.filter(name__startswith='Bulk Tag')
        assert created_tags.count() == 3
        
        for tag in created_tags:
            # 验证使用了默认值 ID=1
            assert tag.created_by.pk == 1
            assert tag.updated_by.pk == 1
            # 验证时间字段自动填充
            assert tag.created_time is not None
            assert tag.updated_time is not None

    def test_bulk_update(self):
        """
        验证批量更新时，审计字段的行为
        注意: bulk_update 不会调用 save()，也不会自动更新 auto_now 字段
        必须手动设置 updated_by 和 updated_time
        """
        user = User.objects.create_user(username='bulk_updater', password='password')
        
        # Initial create
        tags = [Tag(name=f'Bulk Update Tag {i}') for i in range(3)]
        Tag.objects.bulk_create(tags)
        
        # Reload to get PKs
        tags_to_update = list(Tag.objects.filter(name__startswith='Bulk Update Tag'))
        
        # Update fields manually
        update_time = timezone.now()
        for tag in tags_to_update:
            tag.name = f'{tag.name} Updated'
            tag.updated_by = user
            tag.updated_time = update_time
            
        # Perform bulk update
        Tag.objects.bulk_update(tags_to_update, ['name', 'updated_by', 'updated_time'])
        
        updated_tags = Tag.objects.filter(name__endswith='Updated')
        assert updated_tags.count() == 3
        
        for tag in updated_tags:
            assert tag.updated_by == user
            # Allow for small time difference due to db storage precision
            assert abs((tag.updated_time - update_time).total_seconds()) < 1
