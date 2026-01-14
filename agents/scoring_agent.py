"""Агент для оценки приоритета возможностей."""
import json
from typing import Dict
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from config import (
    AI_MODEL,
    AI_TEMPERATURE,
    COMPANY_NAME,
    COMPANY_FOCUS,
    PRIORITY_WEIGHTS,
)
from models.news import RelevanceLevel


class OpportunityScorer:
    """Агент для оценки приоритета возможностей для аутрича."""
    
    def __init__(self):
        """Инициализация агента оценки возможностей."""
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
        return f"""Вы - стратег по развитию бизнеса в сфере EdTech.
Ваша задача - оценить приоритет возможности для аутрича к школе или дистрикту.

Компания: {COMPANY_NAME}
Фокус компании: {COMPANY_FOCUS}

Критерии оценки приоритета:
1. Размер гранта (вес: {PRIORITY_WEIGHTS['grant_amount']})
   - Больше = выше приоритет
   
2. Технологическая релевантность (вес: {PRIORITY_WEIGHTS['tech_relevance']})
   - Насколько технологии в гранте соответствуют фокусу компании
   
3. Срочность (вес: {PRIORITY_WEIGHTS['timeline_urgency']})
   - Есть ли дедлайн? Насколько скоро нужно связаться?
   
4. Географическая близость (вес: {PRIORITY_WEIGHTS['geographic_fit']})
   - Находится ли школа в целевых регионах

Оцените каждый критерий от 0 до 100 и дайте общую оценку приоритета.

Отвечайте ТОЛЬКО в формате JSON."""
    
    def _get_user_prompt(self) -> str:
        """Получить пользовательский промпт."""
        return """Оцените приоритет следующей возможности для аутрича:

Организация: {organization_name}
Тип: {organization_type}
Локация: {city}, {state}
Грант: {grant_name}
Сумма: ${grant_amount}
Источник: {funding_source}
Цель: {grant_purpose}
Технологии: {technology_focus}
Дедлайн: {deadline}

Дополнительная информация:
- Уровень релевантности из предыдущего анализа: {confidence}%
- Упомянутые технологии: {mentioned_technologies}

Верните JSON с полями:
{{
    "grant_amount_score": 0-100,
    "tech_relevance_score": 0-100,
    "timeline_urgency_score": 0-100,
    "geographic_fit_score": 0-100,
    "overall_score": 0-100,
    "priority_level": "high" | "medium" | "low",
    "reasoning": "детальное объяснение оценки",
    "outreach_recommendations": [
        "список рекомендаций для аутрича"
    ],
    "key_talking_points": [
        "ключевые моменты для первого контакта"
    ]
}}

Будьте аналитичны и обоснуйте каждую оценку."""
    
    def score(
        self,
        enriched_data: dict,
        relevance_data: dict
    ) -> Dict:
        """
        Оценивает приоритет возможности.
        
        Args:
            enriched_data: Обогащенные данные о гранте
            relevance_data: Данные о релевантности
            
        Returns:
            Словарь с оценками и рекомендациями
        """
        try:
            # Формируем данные для промпта
            grant_amount = enriched_data.get("grant_amount")
            grant_amount_str = f"{grant_amount:,.0f}" if grant_amount else "не указана"
            
            # Вызываем LLM
            response = self.chain.invoke({
                "organization_name": enriched_data.get("organization_name", "Не указано"),
                "organization_type": enriched_data.get("organization_type", "не указан"),
                "city": enriched_data.get("city", "не указан"),
                "state": enriched_data.get("state", "не указан"),
                "grant_name": enriched_data.get("grant_name", "не указано"),
                "grant_amount": grant_amount_str,
                "funding_source": enriched_data.get("funding_source", "не указан"),
                "grant_purpose": enriched_data.get("grant_purpose", "не указана"),
                "technology_focus": enriched_data.get("technology_focus", "не указаны"),
                "deadline": enriched_data.get("deadline", "не указан"),
                "confidence": relevance_data.get("confidence", 0),
                "mentioned_technologies": ", ".join(relevance_data.get("mentioned_technologies", [])),
            })
            
            # Парсим ответ
            result = self._parse_response(response.content)
            
            # Валидация уровня приоритета
            priority_map = {
                "high": RelevanceLevel.HIGH,
                "medium": RelevanceLevel.MEDIUM,
                "low": RelevanceLevel.LOW,
            }
            
            priority = result.get("priority_level", "low")
            result["priority_level"] = priority_map.get(priority, RelevanceLevel.LOW)
            
            return result
            
        except Exception as e:
            print(f"❌ Ошибка оценки возможности: {e}")
            return {
                "grant_amount_score": 0,
                "tech_relevance_score": 0,
                "timeline_urgency_score": 0,
                "geographic_fit_score": 0,
                "overall_score": 0,
                "priority_level": RelevanceLevel.LOW,
                "reasoning": f"Ошибка оценки: {str(e)}",
                "outreach_recommendations": [],
                "key_talking_points": [],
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
            
            # Удаляем markdown форматирование
            if response.startswith("```json"):
                response = response[7:]
            if response.startswith("```"):
                response = response[3:]
            if response.endswith("```"):
                response = response[:-3]
            
            result = json.loads(response.strip())
            
            # Валидация числовых полей
            for field in ["grant_amount_score", "tech_relevance_score", 
                         "timeline_urgency_score", "geographic_fit_score", "overall_score"]:
                if field in result:
                    try:
                        result[field] = float(result[field])
                        # Ограничиваем диапазон 0-100
                        result[field] = max(0, min(100, result[field]))
                    except (ValueError, TypeError):
                        result[field] = 0
            
            return result
            
        except json.JSONDecodeError as e:
            print(f"⚠️  Ошибка парсинга JSON: {e}")
            print(f"Ответ: {response[:200]}")
            return {}


