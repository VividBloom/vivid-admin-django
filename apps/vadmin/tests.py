import json
import time
from unittest.mock import MagicMock

from django.contrib import admin
from django.contrib.admin.models import LogEntry
from django.contrib.admin.sites import AdminSite
from django.contrib.admin.views.main import PAGE_VAR
from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType
from django.http import JsonResponse
from django.template import Context, Template
from django.test import Client, RequestFactory, TestCase
from django.urls import reverse

from .helpers import VInlineAdminFormSet
from .models import AdminLog, SystemSetting
from .options import VModelAdmin
from .patterns.inline import VStackedInline, VTabularInline

User = get_user_model()

class VAdminTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.superuser, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@example.com',
                'password': 'password'
            }
        )
        if created:
            self.superuser.set_password('password')
            self.superuser.is_superuser = True
            self.superuser.is_staff = True
            self.superuser.save()
        else:
            self.superuser.set_password('password')
            self.superuser.is_superuser = True
            self.superuser.is_staff = True
            self.superuser.save()
            
        self.setting = SystemSetting.objects.create(
            key='test_setting',
            value='test_value',
            is_public=True
        )

    def test_admin_index(self):
        self.client.login(username='admin', password='password')
        response = self.client.get(reverse('admin:index'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'vadmin/index.html')
        self.assertContains(response, 'Vivid Admin')
        
    def test_login_page(self):
        """Test that the login page loads correctly."""
        url = reverse('admin:login')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'vadmin/login.html')

    def test_system_setting_api(self):
        self.client.login(username='admin', password='password')
        response = self.client.get('/api/vadmin/settings/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['key'], 'test_setting')

    def test_admin_stats_api(self):
        self.client.login(username='admin', password='password')
        response = self.client.get('/api/vadmin/logs/stats/')
        self.assertEqual(response.status_code, 200)
        self.assertIn('total_users', response.data)
        self.assertIn('total_logs', response.data)

    def test_adminlog_changelist(self):
        self.client.login(username='admin', password='password')
        url = reverse('admin:vadmin_adminlog_changelist')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'vadmin/change_list.html')
        self.assertTemplateUsed(response, 'admin/pagination.html')
        
    def test_object_history(self):
        self.client.login(username='admin', password='password')
        log = AdminLog.objects.create(
            user=self.superuser,
            action_time='2023-01-01 12:00:00+00:00',
            content_type=ContentType.objects.get_for_model(SystemSetting),
            object_id=self.setting.pk,
            object_repr=str(self.setting),
            action_flag=1,
            change_message='Initial creation'
        )
        url = reverse('admin:vadmin_systemsetting_history', args=[self.setting.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'vadmin/object_history.html')

    def test_system_setting_change_form(self):
        self.client.login(username='admin', password='password')
        url = reverse('admin:vadmin_systemsetting_change', args=[self.setting.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'vadmin/change_form.html')
        self.assertTemplateUsed(response, 'admin/submit_line.html')

    def test_vadmin_tags_load(self):
        """Test that vadmin_tags can be loaded explicitly."""
        try:
            t = Template("{% load vadmin_tags %}")
            t.render(Context())
        except Exception as e:
            self.fail(f"Loading vadmin_tags failed: {e}")

class VAdminTemplateTagTests(TestCase):
    def test_vadmin_paginator_number(self):
        """
        Test that vadmin_paginator_number tag works correctly 
        even if ChangeList (cl) does not have page_var attribute.
        """
        # Create a mock ChangeList object (cl)
        cl = MagicMock()
        # Ensure accessing page_var raises AttributeError to simulate the bug
        # Property mock that raises AttributeError
        type(cl).page_var = property(fget=lambda self: (_ for _ in ()).throw(AttributeError("ChangeList object has no attribute 'page_var'")))
        
        cl.page_num = 1
        cl.get_query_string.return_value = "?p=2"
        
        # Define the template string that uses the tag
        template_string = "{% load vadmin_tags %}{% vadmin_paginator_number cl 2 %}"
        template = Template(template_string)
        
        # Render the template with the context
        context = Context({'cl': cl})
        rendered = template.render(context)
        
        # Verify the output contains the correct link
        self.assertIn('href="?p=2"', rendered)
        self.assertIn('>2</a>', rendered)
        
        # Verify get_query_string was called with correct args: {PAGE_VAR: 2}
        # This confirms the fix uses PAGE_VAR instead of cl.page_var
        cl.get_query_string.assert_called_with({PAGE_VAR: 2})

class AdminLogStackedInline(VStackedInline):
    model = AdminLog
    extra = 1

class AdminLogTabularInline(VTabularInline):
    model = AdminLog
    extra = 1

class UserAdmin(VModelAdmin):
    inlines = [AdminLogStackedInline]
    exclude = ('date_joined',)

class VInlineTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.site = AdminSite()
        self.user = User.objects.create_superuser('admin_inline', 'admin_inline@example.com', 'password')
        self.content_type = ContentType.objects.get_for_model(User)

    def test_inline_formsets_generation(self):
        ma = UserAdmin(User, self.site)
        request = self.factory.get('/admin/users/user/add/')
        request.user = self.user
        
        # Test add view formsets via _create_formsets (internal method but standard)
        # Note: _create_formsets calls get_formsets_with_inlines
        formsets, inline_instances = ma._create_formsets(request, self.user, change=False)
        inline_admin_formsets = ma.get_inline_formsets(request, formsets, inline_instances, self.user)
        
        self.assertEqual(len(inline_admin_formsets), 1)
        self.assertIsInstance(inline_instances[0], VStackedInline)
        
        # Check empty_form availability
        # InlineAdminFormSet has empty_form property
        self.assertTrue(hasattr(inline_admin_formsets[0], 'empty_form'))
        
        # Check JS media
        # Media object is not a simple list, it has ._js which is a list
        media_js = list(inline_instances[0].media._js)
        self.assertTrue(any('inlines.js' in js for js in media_js))

    def test_save_related(self):
        ma = UserAdmin(User, self.site)
        request = self.factory.post('/admin/users/user/add/')
        request.user = self.user
        
        # Mock formset and form
        formset = MagicMock()
        form = MagicMock()
        
        ma.save_related(request, form, [formset], change=False)
        
        # Verify formset.save() was called
        formset.save.assert_called_once()
        # Verify form.save_m2m() was called
        form.save_m2m.assert_called_once()

    def test_tabular_inline_media(self):
        inline = AdminLogTabularInline(User, self.site)
        media_js = list(inline.media._js)
        self.assertTrue(any('inlines.js' in js for js in media_js))
        self.assertEqual(inline.template, "vadmin/edit_inline/tabular.html")

    def test_stacked_inline_media(self):
        inline = AdminLogStackedInline(User, self.site)
        media_js = list(inline.media._js)
        self.assertTrue(any('inlines.js' in js for js in media_js))
        self.assertEqual(inline.template, "vadmin/edit_inline/stacked.html")

    def test_inline_formset_attributes(self):
        """Test that VModelAdmin.get_inline_formsets passes correct attributes."""
        ma = UserAdmin(User, self.site)
        request = self.factory.get('/admin/users/user/add/')
        request.user = self.user
        
        # Configure inline with specific attributes
        inline = ma.inlines[0]
        inline.min_num = 2
        inline.max_num = 5
        inline.extra = 1
        
        formsets, inline_instances = ma._create_formsets(request, self.user, change=False)
        inline_admin_formsets = ma.get_inline_formsets(request, formsets, inline_instances, self.user)
        
        self.assertEqual(len(inline_admin_formsets), 1)
        self.assertIsInstance(inline_admin_formsets[0], VInlineAdminFormSet) # Should be VInlineAdminFormSet
        iaf = inline_admin_formsets[0]
        
        # Check formset attributes passed through
        self.assertEqual(iaf.formset.min_num, 2)
        self.assertEqual(iaf.formset.max_num, 5)
        # extra is handled by formset factory, not directly stored on formset instance usually,
        # but the formset should have correct number of forms.
        # with extra=1 and min_num=2, total forms should be at least 2.
        self.assertTrue(len(iaf.formset.forms) >= 2)

    def test_ajax_save_success(self):
        """Test AJAX save functionality."""
        ma = UserAdmin(User, self.site)
        # Mock add_view request
        data = {
            'username': 'ajax_user',
            'password': 'password',
            'email': 'ajax@example.com',
            'adminlog_set-TOTAL_FORMS': '1',
            'adminlog_set-INITIAL_FORMS': '0',
            'adminlog_set-MIN_NUM_FORMS': '0',
            'adminlog_set-MAX_NUM_FORMS': '1000',
            'adminlog_set-0-action_flag': '1',
            'adminlog_set-0-change_message': 'Test log',
            'adminlog_set-0-content_type': self.content_type.pk,
            'adminlog_set-0-object_id': '1',
            'adminlog_set-0-object_repr': 'Test',
            # 'adminlog_set-0-user': self.user.pk, # Should not provide parent FK
        }
        
        request = self.factory.post('/admin/users/user/add/', data, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        request.user = self.user
        
        # Mock messages and session
        from django.contrib.messages.storage.fallback import FallbackStorage
        from django.contrib.sessions.middleware import SessionMiddleware
        middleware = SessionMiddleware(lambda x: None)
        middleware.process_request(request)
        request.session.save()
        messages = FallbackStorage(request)
        setattr(request, '_messages', messages)
        
        # We need to ensure CSRF check passes or is disabled.
        # Usually RequestFactory requests don't check CSRF unless middleware is active.
        # But add_view uses admin template which has csrf token.
        # Let's see if it works.
        setattr(request, '_dont_enforce_csrf_checks', True)
        
        response = ma.add_view(request)
        
        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(response, JsonResponse)
        content = json.loads(response.content)
        self.assertEqual(content['status'], 'success', msg=f"AJAX Save Failed: {content.get('errors')}")
        
        # Verify user created
        self.assertTrue(User.objects.filter(username='ajax_user').exists())
        # Verify inline created
        new_user = User.objects.get(username='ajax_user')
        self.assertTrue(AdminLog.objects.filter(user=new_user, change_message='Test log').exists())

    def test_ajax_save_validation_error(self):
        """Test AJAX save validation error handling."""
        ma = UserAdmin(User, self.site)
        # Invalid data (missing password)
        data = {
            'username': 'ajax_user_fail',
            # 'password': 'password', # Missing
            'email': 'ajax_fail@example.com',
            'adminlog_set-TOTAL_FORMS': '1',
            'adminlog_set-INITIAL_FORMS': '0',
            'adminlog_set-MIN_NUM_FORMS': '0',
            'adminlog_set-MAX_NUM_FORMS': '1000',
            'adminlog_set-0-action_flag': '1',
            'adminlog_set-0-change_message': 'Test log',
            # Missing required fields for inline? AdminLog fields are mostly optional or auto-filled?
            # Let's make main form fail first.
        }
        
        request = self.factory.post('/admin/users/user/add/', data, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        request.user = self.user
        
        from django.contrib.messages.storage.fallback import FallbackStorage
        from django.contrib.sessions.middleware import SessionMiddleware
        middleware = SessionMiddleware(lambda x: None)
        middleware.process_request(request)
        request.session.save()
        messages = FallbackStorage(request)
        setattr(request, '_messages', messages)
        setattr(request, '_dont_enforce_csrf_checks', True)
        
        response = ma.add_view(request)
        
        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(response, JsonResponse)
        content = json.loads(response.content)
        self.assertEqual(content['status'], 'error')
        # Check specific error
        # User creation form usually requires password1/2.
        # But UserAdmin uses UserCreationForm or similar? 
        # Standard UserAdmin uses a form that requires password.
        # We are using VModelAdmin(UserAdmin) which uses standard ModelForm unless overridden.
        # Let's check if 'password' is in errors.
        # Actually standard User admin add form requires password.
        # But we are using User model directly in tests.py: UserAdmin(VModelAdmin).
        # It uses standard ModelForm for User.
        # User model usually doesn't require password on model level (blank=False usually).
        # But let's check username unique constraint failure.
        
        # Create user first
        User.objects.create_user('ajax_user_fail', 'fail@example.com', 'password')
        
        # Try to create again
        data['password'] = 'password'
        
        response = ma.add_view(request)
        content = json.loads(response.content)
        
        self.assertEqual(content['status'], 'error')
        self.assertIn('username', content['errors'])

    def test_bulk_save_performance(self):
        """Test bulk save performance with 1000 inlines."""
        ma = UserAdmin(User, self.site)
        ma.bulk_inline_save = True # Ensure bulk is enabled
        
        # Prepare data
        data = {
            'username': 'perf_user',
            'password': 'password',
            'email': 'perf@example.com',
            'adminlog_set-TOTAL_FORMS': '1000',
            'adminlog_set-INITIAL_FORMS': '0',
            'adminlog_set-MIN_NUM_FORMS': '0',
            'adminlog_set-MAX_NUM_FORMS': '1000',
        }
        for i in range(1000):
            prefix = f'adminlog_set-{i}'
            data[f'{prefix}-action_flag'] = '1'
            data[f'{prefix}-change_message'] = f'Log {i}'
            data[f'{prefix}-content_type'] = self.content_type.pk
            data[f'{prefix}-object_id'] = '1'
            data[f'{prefix}-object_repr'] = f'Repr {i}'
            # data[f'{prefix}-user'] = self.user.pk # Should not provide parent FK
            
        request = self.factory.post('/admin/users/user/add/', data, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        request.user = self.user
        
        from django.contrib.messages.storage.fallback import FallbackStorage
        from django.contrib.sessions.middleware import SessionMiddleware
        middleware = SessionMiddleware(lambda x: None)
        middleware.process_request(request)
        request.session.save()
        messages = FallbackStorage(request)
        setattr(request, '_messages', messages)
        setattr(request, '_dont_enforce_csrf_checks', True)
        
        start_time = time.time()
        response = ma.add_view(request)
        end_time = time.time()
        
        self.assertEqual(response.status_code, 200)
        content = json.loads(response.content)
        self.assertEqual(content['status'], 'success', msg=f"Bulk Save Failed: {content.get('errors')}")
        
        duration = end_time - start_time
        print(f"Bulk save 1000 items took: {duration:.4f}s")
        
        # Verify count
        new_user = User.objects.get(username='perf_user')
        count = AdminLog.objects.filter(user=new_user).count()
        self.assertEqual(count, 1000)
        
        # Assert performance (soft assertion for local dev, might depend on machine)
        # But we aim for < 0.5s.
        # In a test environment with SQLite and coverage, it might be slower.
        self.assertLess(duration, 5.0) # Increased threshold for CI/coverage overhead

    def test_transaction_rollback(self):
        """Test transaction rollback on error during bulk save."""
        ma = UserAdmin(User, self.site)
        ma.bulk_inline_save = True
        
        # Prepare data
        data = {
            'username': 'rollback_user',
            'password': 'password',
            'email': 'rollback@example.com',
            'adminlog_set-TOTAL_FORMS': '1',
            'adminlog_set-INITIAL_FORMS': '0',
            'adminlog_set-MIN_NUM_FORMS': '0',
            'adminlog_set-MAX_NUM_FORMS': '1000',
            'adminlog_set-0-action_flag': '1',
            'adminlog_set-0-change_message': 'Log 1',
            'adminlog_set-0-content_type': self.content_type.pk,
            'adminlog_set-0-object_id': '1',
            'adminlog_set-0-object_repr': 'Repr 1',
            # 'adminlog_set-0-user': self.user.pk,
        }
        
        request = self.factory.post('/admin/users/user/add/', data, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        request.user = self.user
        
        from django.contrib.messages.storage.fallback import FallbackStorage
        from django.contrib.sessions.middleware import SessionMiddleware
        middleware = SessionMiddleware(lambda x: None)
        middleware.process_request(request)
        request.session.save()
        messages = FallbackStorage(request)
        setattr(request, '_messages', messages)
        setattr(request, '_dont_enforce_csrf_checks', True)
        
        # Mock bulk_create to raise error
        original_bulk_create = AdminLog.objects.bulk_create
        
        def side_effect(*args, **kwargs):
            raise Exception("DB Error")
            
        AdminLog.objects.bulk_create = MagicMock(side_effect=side_effect)
        
        try:
            # We expect an exception to be raised
            with self.assertRaises(Exception):
                 ma.add_view(request)
            
            # Verify user was NOT created (rollback worked)
            # This depends on atomic block covering both parent and inline save
            self.assertFalse(User.objects.filter(username='rollback_user').exists())
            
        finally:
            AdminLog.objects.bulk_create = original_bulk_create
