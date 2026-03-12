import hashlib
import logging

import requests

from .models import Glossary, LLMConfig, TranslationCache

logger = logging.getLogger(__name__)

class LLMService:
    @staticmethod
    def generate(prompt, config: LLMConfig):
        """
        Generic LLM generation method.
        """
        try:
            if config.provider == LLMConfig.Provider.OLLAMA:
                return LLMService._call_ollama(prompt, config)
            elif config.provider == LLMConfig.Provider.VLLM:
                # vLLM usually provides OpenAI compatible API
                return LLMService._call_openai_compatible(prompt, config)
            elif config.provider == LLMConfig.Provider.OPENAI:
                return LLMService._call_openai_compatible(prompt, config)
            else:
                raise NotImplementedError(f"Provider {config.provider} not supported")
        except Exception as e:
            logger.error(f"LLM Generation failed: {e}")
            raise

    @staticmethod
    def _call_ollama(prompt, config):
        # Try OpenAI compatible endpoint first if base_url ends with v1
        if config.base_url.endswith('/v1'):
             return LLMService._call_openai_compatible(prompt, config)
        
        # Native Ollama API: /api/generate
        url = f"{config.base_url.rstrip('/')}/api/generate"
        payload = {
            "model": config.model_name,
            "prompt": prompt,
            "stream": False
        }
        
        response = requests.post(url, json=payload, timeout=120)
        response.raise_for_status()
        data = response.json()
        return data.get('response', '')

    @staticmethod
    def _call_openai_compatible(prompt, config):
        url = f"{config.base_url.rstrip('/')}/chat/completions"
        headers = {
            "Content-Type": "application/json"
        }
        if config.api_key:
            headers["Authorization"] = f"Bearer {config.api_key}"
            
        payload = {
            "model": config.model_name,
            "messages": [
                {"role": "system", "content": "You are a professional translator."},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.3
        }
        
        response = requests.post(url, json=payload, headers=headers, timeout=120)
        response.raise_for_status()
        data = response.json()
        return data['choices'][0]['message']['content']


class TranslationService:
    @staticmethod
    def translate(text, source_lang='auto', target_lang='en', config: LLMConfig = None):
        if not config:
            config = LLMConfig.objects.filter(is_active=True).first()
            if not config:
                raise Exception("No active LLM configuration found")
        
        # 1. Check Cache
        cache_key = TranslationService._generate_hash(text, source_lang, target_lang, config.model_name)
        cached = TranslationCache.objects.filter(source_hash=cache_key).first()
        if cached:
            return cached.target_text

        # 2. Build Prompt with Glossary
        glossary_terms = Glossary.objects.filter(source_lang=source_lang, target_lang=target_lang)
        glossary_dict = {t.source_term: t.target_term for t in glossary_terms}
        
        prompt = TranslationService._build_prompt(text, source_lang, target_lang, glossary_dict)

        # 3. Call LLM
        translated_text = LLMService.generate(prompt, config)
        
        # Clean up result (sometimes LLM adds quotes or extra text)
        translated_text = translated_text.strip()
        
        # 4. Save Cache
        try:
            TranslationCache.objects.create(
                source_hash=cache_key,
                source_text=text,
                target_text=translated_text,
                source_lang=source_lang,
                target_lang=target_lang,
                model_name=config.model_name
            )
        except Exception as e:
            logger.warning(f"Failed to save translation cache: {e}")
        
        return translated_text

    @staticmethod
    def _generate_hash(text, src, tgt, model):
        content = f"{text}|{src}|{tgt}|{model}"
        return hashlib.md5(content.encode('utf-8')).hexdigest()

    @staticmethod
    def _build_prompt(text, src, tgt, glossary):
        glossary_text = ""
        if glossary:
            glossary_text = "\nGlossary (Use these terms strictly):\n"
            for k, v in glossary.items():
                glossary_text += f"- {k}: {v}\n"
        
        prompt = f"""Translate the following text from {src} to {tgt}.
Only return the translated text, do not include any explanations or notes.
{glossary_text}
Text:
{text}
"""
        return prompt
