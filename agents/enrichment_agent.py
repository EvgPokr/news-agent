"""Агент для обогащения данных о возможностях."""
import json
from typing import Optional
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from config import AI_MODEL, AI_TEMPERATURE, COMPANY_FOCUS
from models.news import NewsArticle, GrantOpportunityData


class DataEnricher:
    """Агент для извлечения детальной информации о грантах."""
    
    def __init__(self):
        """Инициализация агента обогащения данных."""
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
        return f"""Вы - специалист по извлечению структурированной информации из новостных статей.
Ваша задача - извлечь все детали о гранте или RFP для школы/дистрикта.

Фокус компании: {COMPANY_FOCUS}

Извлекайте следующую информацию:
1. Название организации (школа, дистрикт)
2. Тип организации (school, district, consortium)
3. Локация (штат, город)
4. Название гранта/программы
5. Сумма гранта (в долларах)
6. Источник финансирования
7. Цель гранта
8. Технологический фокус (какие технологии будут использоваться)
9. Контактная информация (email, телефон, сайт)
10. Дедлайн (если упоминается)
11. Ключевые слова

Будьте точны и извлекайте только ту информацию, которая явно указана в тексте.
Если информация отсутствует - используйте null.

Отвечайте ТОЛЬКО в формате JSON."""
    
    def _get_user_prompt(self) -> str:
        """Получить пользовательский промпт."""
        return """Извлеките детальную информацию из следующей новостной статьи:

Заголовок: {title}
Источник: {source}
Дата: {published_date}
URL: {url}
Контент: {content}

Верните JSON со следующими полями:
{{
    "organization_name": "название школы/дистрикта",
    "organization_type": "school" | "district" | "consortium" | null,
    "state": "штат (двухбуквенный код, например CA, TX)",
    "city": "город",
    "grant_name": "название гранта/программы",
    "grant_amount": число или null,
    "funding_source": "источник финансирования",
    "grant_purpose": "описание цели гранта",
    "technology_focus": "какие технологии будут использоваться",
    "contact_info": {{
        "website": "url или null",
        "email": "email или null",
        "phone": "телефон или null"
    }},
    "deadline": "YYYY-MM-DD или null",
    "keywords": ["ключевые", "слова"]
}}

Будьте максимально точны и извлекайте только явно упомянутую информацию."""
    
    def enrich(self, article: NewsArticle, relevance_data: dict) -> Optional[dict]:
        """
        Обогащает данные о возможности гранта.
        
        Args:
            article: Новостная статья
            relevance_data: Данные о релевантности от предыдущего агента
            
        Returns:
            Словарь с обогащенными данными или None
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
                "content": content[:8000],  # Больший лимит для детального анализа
            })
            
            # Парсим ответ
            result = self._parse_response(response.content)
            
            # Добавляем данные из релевантности
            if relevance_data.get("organization_mentioned"):
                result["organization_name"] = result.get("organization_name") or relevance_data["organization_mentioned"]
            
            if relevance_data.get("mentioned_technologies"):
                existing_keywords = result.get("keywords", [])
                result["keywords"] = list(set(existing_keywords + relevance_data["mentioned_technologies"]))
            
            return result
            
        except Exception as e:
            print(f"❌ Ошибка обогащения данных: {e}")
            return None
    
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
            
            # Удаляем markdown форматирование
            if response.startswith("```json"):
                response = response[7:]
            if response.startswith("```"):
                response = response[3:]
            if response.endswith("```"):
                response = response[:-3]
            
            result = json.loads(response.strip())
            
            # Очистка и валидация данных
            if result.get("grant_amount"):
                try:
                    # Пытаемся преобразовать в число
                    amount = result["grant_amount"]
                    if isinstance(amount, str):
                        # Удаляем символы валюты и запятые
                        amount = amount.replace("$", "").replace(",", "").strip()
                        result["grant_amount"] = float(amount)
                except (ValueError, TypeError):
                    result["grant_amount"] = None
            
            return result
            
        except json.JSONDecodeError as e:
            print(f"⚠️  Ошибка парсинга JSON: {e}")
            print(f"Ответ: {response[:200]}")
            return {}


