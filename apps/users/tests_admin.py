import uuid

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.test import Client, TestCase
from django.urls import reverse

User = get_user_model()

class UserAdminTests(TestCase):
    def setUp(self):
        self.client = Client()
        # Create a unique admin user to avoid conflicts
        self.admin_username = f'admin_{uuid.uuid4().hex[:8]}'
        self.superuser = User.objects.create_superuser(
            username=self.admin_username,
            email='admin@example.com',
            password='password'
        )
        # Create a test user
        self.test_username = f'testuser_{uuid.uuid4().hex[:8]}'
        self.user = User.objects.create_user(
            username=self.test_username,
            email='test@example.com',
            password='password'
        )
        self.group = Group.objects.create(name='Test Group')
        self.permission = Permission.objects.first() # Get any permission
        self.client.force_login(self.superuser)

    def test_user_change_permissions(self):
        """Test that changing user groups and permissions persists."""
        url = reverse('admin:users_user_change', args=[self.user.pk])
        
        # Data payload for the change form
        # Note: We must include all required fields. 
        # UserAdmin form usually requires username, password (hash) handling etc.
        # But for M2M, we post the M2M fields.
        
        data = {
            'username': self.user.username,
            # 'password': self.user.password, # Password is usually excluded or read-only in change form
            'email': self.user.email,
            'is_active': 'on',
            'is_staff': 'on',
            'date_joined_0': '2023-01-01',
            'date_joined_1': '12:00:00',
            'groups': [str(self.group.pk)],
            'user_permissions': [str(self.permission.pk)],
        }
        
        response = self.client.post(url, data)
        
        # Check for redirect (success)
        self.assertRedirects(response, reverse('admin:users_user_changelist'))
        
        # Refresh user from DB
        self.user.refresh_from_db()
        
        # Check groups
        self.assertIn(self.group, self.user.groups.all())
        
        # Check permissions
        self.assertIn(self.permission, self.user.user_permissions.all())

    def test_change_form_loads_js(self):
        """Test that the change form loads the necessary JavaScript for M2M widgets."""
        url = reverse('admin:users_user_change', args=[self.user.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        
        # Check for admin/js/core.js or similar
        self.assertContains(response, 'admin/js/core.js')
        # Check for SelectBox.js or SelectFilter2.js which handles the M2M widget
        self.assertContains(response, 'admin/js/SelectBox.js')
        self.assertContains(response, 'admin/js/SelectFilter2.js')
