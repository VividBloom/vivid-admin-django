from unittest.mock import MagicMock, patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from apps.translation.models import Glossary, LLMConfig, TranslationTask
from apps.translation.services import LLMService, TranslationService

User = get_user_model()

class TranslationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password')
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)
        
        self.llm_config = LLMConfig.objects.create(
            name='Test LLM',
            provider=LLMConfig.Provider.OLLAMA,
            base_url='http://localhost:11434',
            model_name='qwen:7b',
            is_active=True
        )
        
        self.glossary = Glossary.objects.create(
            source_term='AI',
            target_term='人工智能',
            source_lang='en',
            target_lang='zh',
            domain='tech'
        )

    def test_create_llm_config(self):
        self.assertEqual(LLMConfig.objects.count(), 1)
        self.assertEqual(self.llm_config.name, 'Test LLM')

    def test_create_glossary(self):
        self.assertEqual(Glossary.objects.count(), 1)
        self.assertEqual(self.glossary.target_term, '人工智能')

    @patch('apps.translation.services.LLMService.generate')
    def test_translation_service(self, mock_generate):
        mock_generate.return_value = '你好世界'
        
        result = TranslationService.translate(
            text='Hello World',
            source_lang='en',
            target_lang='zh',
            config=self.llm_config
        )
        
        self.assertEqual(result, '你好世界')
        mock_generate.assert_called_once()
        
        # Verify glossary was used in prompt
        args, _ = mock_generate.call_args
        prompt = args[0]
        self.assertIn('Glossary', prompt)
        self.assertIn('AI: 人工智能', prompt)

    @patch('apps.translation.services.LLMService.generate')
    def test_api_translate_text_sync(self, mock_generate):
        mock_generate.return_value = '你好'
        
        data = {
            'text': 'Hello',
            'source_lang': 'en',
            'target_lang': 'zh',
            'async_mode': False
        }
        
        response = self.client.post('/api/translation/tasks/text/', data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['translated_text'], '你好')

    @patch('apps.translation.tasks.translate_text_task.delay')
    def test_api_translate_text_async(self, mock_task):
        data = {
            'text': 'Hello',
            'source_lang': 'en',
            'target_lang': 'zh',
            'async_mode': True
        }
        
        response = self.client.post('/api/translation/tasks/text/', data)
        self.assertEqual(response.status_code, status.HTTP_202_ACCEPTED)
        self.assertTrue(TranslationTask.objects.exists())
        mock_task.assert_called_once()

    def test_glossary_api(self):
        response = self.client.get('/api/translation/glossary/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        data = response.data
        if 'results' in data:
            results = data['results']
        else:
            results = data

        # Check if at least our created glossary is present
        self.assertGreaterEqual(len(results), 1)
        # Check content of the first item (assuming ordering) or find our item
        found = False
        for item in results:
            if item['source_term'] == 'AI':
                self.assertEqual(item['target_term'], '人工智能')
                found = True
                break
        self.assertTrue(found)

    def test_config_api_permission(self):
        # Regular user should not access config
        self.client.force_authenticate(user=self.user)
        response = self.client.get('/api/translation/configs/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        
        # Admin user should access config
        admin_user = User.objects.create_superuser(username='admin_test', password='password', email='admin_test@example.com')
        self.client.force_authenticate(user=admin_user)
        response = self.client.get('/api/translation/configs/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
