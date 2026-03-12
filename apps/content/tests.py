
import os

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework import status
from rest_framework.test import APITestCase

from apps.content.models import Article, Category, File, Tag

User = get_user_model()

class ContentTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpassword123',
            email='test@example.com'
        )
        self.category = Category.objects.create(name='Test Category', slug='test-category')
        self.tag = Tag.objects.create(name='Test Tag')
        self.article_url = '/api/content/articles/'
        self.file_url = '/api/content/files/'

    def test_create_article(self):
        """测试创建文章"""
        self.client.force_authenticate(user=self.user)
        data = {
            'title': 'Test Article',
            'slug': 'test-article',
            'content': 'This is a test article.',
            'category': self.category.id,
            'tags': [self.tag.id],
            'status': 'published'
        }
        response = self.client.post(self.article_url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        res_json = response.json()
        self.assertEqual(res_json['data']['title'], 'Test Article')
        self.assertEqual(res_json['data']['author'], self.user.id)

    def test_get_article_list(self):
        """测试获取文章列表"""
        Article.objects.create(
            title='Existing Article',
            slug='existing-article',
            content='Content',
            author=self.user,
            category=self.category,
            status='published'
        )
        
        # Anonymous user can read
        response = self.client.get(self.article_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        res_json = response.json()
        self.assertGreaterEqual(len(res_json['data']['results']), 1)

    def test_update_article(self):
        """测试更新文章"""
        article = Article.objects.create(
            title='Old Title',
            slug='old-title',
            content='Content',
            author=self.user,
            category=self.category,
            status='draft'
        )
        
        self.client.force_authenticate(user=self.user)
        url = f'{self.article_url}{article.id}/'
        data = {
            'title': 'New Title',
            'category': self.category.id
        }
        response = self.client.patch(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        res_json = response.json()
        self.assertEqual(res_json['data']['title'], 'New Title')

    def test_delete_article(self):
        """测试删除文章"""
        article = Article.objects.create(
            title='To Delete',
            slug='to-delete',
            content='Content',
            author=self.user,
            category=self.category,
            status='draft'
        )
        
        self.client.force_authenticate(user=self.user)
        url = f'{self.article_url}{article.id}/'
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Article.objects.filter(id=article.id).exists())

    def test_file_upload(self):
        """测试文件上传"""
        self.client.force_authenticate(user=self.user)
        file_content = b'test file content'
        file = SimpleUploadedFile('test.txt', file_content, content_type='text/plain')
        
        data = {
            'file': file
        }
        response = self.client.post(self.file_url, data, format='multipart')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        res_json = response.json()
        self.assertEqual(res_json['data']['name'], 'test.txt')
        self.assertEqual(res_json['data']['size'], len(file_content))
        self.assertEqual(res_json['data']['mime_type'], 'text/plain')
        
        # Verify DB
        file_obj = File.objects.get(id=res_json['data']['id'])
        self.assertTrue(file_obj.file)
        self.assertEqual(file_obj.uploader, self.user)
        
        # Cleanup
        if file_obj.file:
            if os.path.exists(file_obj.file.path):
                os.remove(file_obj.file.path)
