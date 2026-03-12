
from django.contrib.auth import get_user_model
from django.contrib.auth.models import ContentType, Group, Permission
from django.test import RequestFactory, TestCase
from rest_framework import status
from rest_framework.test import APIClient, APITestCase

from apps.auth.middleware import RBACMiddleware
from apps.auth.models import Menu, RoleProfile
from apps.auth.serializers import MenuSerializer

User = get_user_model()

class RBACTests(TestCase):
    def setUp(self):
        # Create permissions
        content_type = ContentType.objects.get_for_model(User)
        self.perm_view = Permission.objects.create(codename='view_user_custom', name='Can view user', content_type=content_type)
        self.perm_edit = Permission.objects.create(codename='change_user_custom', name='Can change user', content_type=content_type)
        self.perm_delete = Permission.objects.create(codename='delete_user_custom', name='Can delete user', content_type=content_type)

        # Create Roles (Groups)
        self.role_admin = Group.objects.create(name='Admin')
        self.role_editor = Group.objects.create(name='Editor')
        self.role_viewer = Group.objects.create(name='Viewer')

        # Setup inheritance: Admin -> Editor -> Viewer
        # Admin inherits Editor, Editor inherits Viewer
        RoleProfile.objects.create(group=self.role_viewer)
        RoleProfile.objects.create(group=self.role_editor, parent=self.role_viewer)
        RoleProfile.objects.create(group=self.role_admin, parent=self.role_editor)
        
        # Assign permissions to roles
        self.role_viewer.permissions.add(self.perm_view)
        self.role_editor.permissions.add(self.perm_edit)
        self.role_admin.permissions.add(self.perm_delete)
        
        # Create Users
        self.user_viewer = User.objects.create_user(username='viewer', password='password')
        self.user_viewer.groups.add(self.role_viewer)
        
        self.user_editor = User.objects.create_user(username='editor', password='password')
        self.user_editor.groups.add(self.role_editor)
        
        self.user_admin = User.objects.create_user(username='rbac_admin', password='password')
        self.user_admin.groups.add(self.role_admin)

    def test_role_inheritance(self):
        # Viewer should have view_user
        self.assertTrue(self.user_viewer.has_perm('users.view_user_custom'))
        self.assertFalse(self.user_viewer.has_perm('users.change_user_custom'))
        
        # Editor should have change_user AND view_user (inherited from Viewer)
        self.assertTrue(self.user_editor.has_perm('users.change_user_custom'))
        self.assertTrue(self.user_editor.has_perm('users.view_user_custom'))
        self.assertFalse(self.user_editor.has_perm('users.delete_user_custom'))
        
        # Admin should have delete_user AND change_user (inherited) AND view_user (inherited)
        self.assertTrue(self.user_admin.has_perm('users.delete_user_custom'))
        self.assertTrue(self.user_admin.has_perm('users.change_user_custom'))
        self.assertTrue(self.user_admin.has_perm('users.view_user_custom'))

    def test_menu_permission_filtering(self):
        # Create Root Menu
        root_menu = Menu.objects.create(name='Root', sort=0)
        
        # Create Children Menus
        menu_view = Menu.objects.create(name='View Menu', permission=self.perm_view, parent=root_menu, sort=1)
        menu_edit = Menu.objects.create(name='Edit Menu', permission=self.perm_edit, parent=root_menu, sort=2)
        menu_delete = Menu.objects.create(name='Delete Menu', permission=self.perm_delete, parent=root_menu, sort=3)
        menu_public = Menu.objects.create(name='Public Menu', parent=root_menu, sort=0)

        # Test Viewer Menus (via children filtering in Serializer)
        request = RequestFactory().get('/')
        request.user = self.user_viewer
        serializer = MenuSerializer(root_menu, context={'request': request})
        data = serializer.data
        children = data['children']
        
        # Should see Public and View
        self.assertEqual(len(children), 2)
        self.assertEqual(children[0]['name'], 'Public Menu')
        self.assertEqual(children[1]['name'], 'View Menu')

        # Test Editor Menus
        request.user = self.user_editor
        serializer = MenuSerializer(root_menu, context={'request': request})
        data = serializer.data
        children = data['children']
        self.assertEqual(len(children), 3) # Public + View + Edit

        # Test Admin Menus
        request.user = self.user_admin
        serializer = MenuSerializer(root_menu, context={'request': request})
        data = serializer.data
        children = data['children']
        self.assertEqual(len(children), 4) # All

    def test_rbac_middleware(self):
        # Setup Middleware
        middleware = RBACMiddleware(lambda request: None)
        factory = RequestFactory()
        
        # Create Menu with path
        # Use a path that is NOT in whitelist
        Menu.objects.create(name='Restricted', path='/restricted/', permission=self.perm_delete)
        
        # Test access denied (Viewer -> /restricted/)
        request = factory.get('/restricted/')
        request.user = self.user_viewer
        
        # Middleware raises PermissionDenied
        with self.assertRaises(Exception):
             middleware.process_request(request)
        
        # Test access allowed (Admin -> /restricted/)
        request = factory.get('/restricted/')
        request.user = self.user_admin
        response = middleware.process_request(request)
        self.assertIsNone(response)

class APIPermissionTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='api_user', password='password')
        self.client.force_authenticate(user=self.user)
        
    def test_users_api_permission(self):
        # Default user has no permissions
        url = '/api/users/'
        response = self.client.get(url)
        # HasModelPermission should block it
        # GET requires 'users.view_user'
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        
        # Grant permission
        content_type = ContentType.objects.get_for_model(User)
        # Ensure 'view_user' permission exists (Django creates it)
        perm = Permission.objects.get(codename='view_user', content_type=content_type)
        self.user.user_permissions.add(perm)
        
        # Refresh user permissions cache
        self.user = User.objects.get(id=self.user.id)
        self.client.force_authenticate(user=self.user)
        
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
