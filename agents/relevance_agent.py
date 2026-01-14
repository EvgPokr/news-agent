"""Агент для анализа релевантности новостей."""
import json
from typing import Optional
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from config import (
    AI_MODEL,
    AI_TEMPERATURE,
    COMPANY_NAME,
    COMPANY_FOCUS,
    RELEVANCE_CRITERIA,
)
from models.news import NewsArticle


class RelevanceAnalyzer:
    """Агент для определения релевантности новостей для EdTech компании."""
    
    def __init__(self):
        """Инициализация агента анализа релевантности."""
        self.llm = ChatOpenAI(
            model_name=AI_MODEL,
            temperature=AI_TEMPERATURE,
        )
        
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", self._get_system_prompt()),
            ("user", self._get_user_prompt()),
        ])
        
        self.chain = self.prompt | self.llm
    
    def _get_system_prompt(self) -> str:
        """Получить системный промпт для агента."""
        return f"""Вы - эксперт-аналитик в сфере образовательных технологий (EdTech).
Ваша задача - анализировать новостные статьи и определять, содержат ли они информацию 
о грантах или RFP (Request for Proposal) для школ и школьных дистриктов в США.

Компания: {COMPANY_NAME}
Фокус компании: {COMPANY_FOCUS}

Релевантная новость должна содержать информацию о:
- Получении гранта школой или дистриктом
- Объявлении RFP (Request for Proposal)
- Финансировании образовательных технологических проектов
- ESSER funds, Title I grants, или других образовательных грантах
- Планах по внедрению технологий в школах

Ключевые критерии релевантности:
- Минимальная сумма гранта: ${RELEVANCE_CRITERIA['min_grant_amount']:,}
- Релевантные технологии: {', '.join(RELEVANCE_CRITERIA['relevant_keywords'])}
- Целевые уровни образования: {', '.join(RELEVANCE_CRITERIA['target_grades'])}

Отвечайте ТОЛЬКО в формате JSON."""
    
    def _get_user_prompt(self) -> str:
        """Получить пользовательский промпт."""
        return """Проанализируйте следующую новостную статью:

Заголовок: {title}
Источник: {source}
Дата: {published_date}
URL: {url}
Контент: {content}

Определите:
1. Содержит ли статья информацию о гранте или RFP для школы/дистрикта?
2. Релевантна ли эта возможность для компании в сфере EdTech?
3. Упоминаются ли технологии, подходящие для цифрового образования?

Верните JSON с полями:
{{
    "is_relevant": true/false,
    "confidence": 0-100,
    "reasoning": "краткое объяснение решения",
    "mentioned_technologies": ["список технологий"],
    "grant_indicators": ["индикаторы наличия гранта"],
    "organization_mentioned": "название школы/дистрикта или null"
}}"""
    
    def analyze(self, article: NewsArticle) -> dict:
        """
        Анализирует релевантность новостной статьи.
        
        Args:
            article: Новостная статья для анализа
            
        Returns:
            Словарь с результатами анализа
        """
        try:
            # Формируем контент для анализа
            content = article.content or article.title
            
            # Вызываем LLM
            response = self.chain.invoke({
                "title": article.title,
                "source": article.source,
                "published_date": article.published_date,
                "url": article.url,
                "content": content[:5000],  # Ограничиваем длину
            })
            
            # Парсим ответ
            result = self._parse_response(response.content)
            
            return result
            
        except Exception as e:
            print(f"❌ Ошибка анализа релевантности: {e}")
            return {
                "is_relevant": False,
                "confidence": 0,
                "reasoning": f"Ошибка анализа: {str(e)}",
                "mentioned_technologies": [],
                "grant_indicators": [],
                "organization_mentioned": None,
            }
    
    def _parse_response(self, response: str) -> dict:
        """
        Парсит ответ от LLM.
        
        Args:
            response: Ответ от LLM
            
        Returns:
            Словарь с результатами
        """
        try:
            # Пытаемся извлечь JSON из ответа
            response = response.strip()
            
            # Удаляем markdown форматирование если есть
            if response.startswith("```json"):
                response = response[7:]
            if response.startswith("```"):
                response = response[3:]
            if response.endswith("```"):
                response = response[:-3]
            
            result = json.loads(response.strip())
            
            # Валидация обязательных полей
            required_fields = ["is_relevant", "confidence", "reasoning"]
            for field in required_fields:
                if field not in result:
                    result[field] = False if field == "is_relevant" else 0 if field == "confidence" else "N/A"
            
            return result
            
        except json.JSONDecodeError as e:
            print(f"⚠️  Ошибка парсинга JSON: {e}")
            print(f"Ответ: {response[:200]}")
            return {
                "is_relevant": False,
                "confidence": 0,
                "reasoning": "Ошибка парсинга ответа",
                "mentioned_technologies": [],
                "grant_indicators": [],
                "organization_mentioned": None,
            }


