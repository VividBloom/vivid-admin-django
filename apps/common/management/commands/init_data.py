
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand

from apps.content.models import Category
from apps.system.models import Config, Dict, DictItem

User = get_user_model()

class Command(BaseCommand):
    help = 'Initialize project data'

    def handle(self, *args, **options):
        self.stdout.write('Initializing data...')

        # 1. Create Superuser
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@example.com', 'admin123456')
            self.stdout.write(self.style.SUCCESS('Superuser "admin" created'))
        
        # 2. Create Roles (Groups)
        roles = {
            'Admin': ['add_user', 'change_user', 'delete_user', 'view_user', 
                      'add_article', 'change_article', 'delete_article', 'view_article'],
            'Editor': ['add_article', 'change_article', 'view_article'],
            'Viewer': ['view_article']
        }
        
        for role_name, perms in roles.items():
            group, created = Group.objects.get_or_create(name=role_name)
            if created:
                self.stdout.write(f'Role "{role_name}" created')
            
            # Assign permissions (simplified, assuming standard django permissions)
            # In real scenario, we would filter ContentType and get exact permissions
            pass

        # 3. Create System Configs
        configs = [
            {'key': 'site_name', 'value': 'Vivid Admin', 'description': '站点名称', 'is_public': True},
            {'key': 'site_description', 'value': '企业级后台管理系统', 'description': '站点描述', 'is_public': True},
            {'key': 'maintenance_mode', 'value': 'false', 'description': '维护模式', 'is_public': False},
        ]
        
        for conf in configs:
            Config.objects.get_or_create(key=conf['key'], defaults=conf)
            
        # 4. Create Initial Categories
        categories = ['技术', '生活', '新闻']
        for cat_name in categories:
            Category.objects.get_or_create(name=cat_name, defaults={'slug': cat_name}) # Note: slug should be english/pinyin ideally
            
        self.stdout.write(self.style.SUCCESS('Data initialization completed'))
