"""Базовый класс для коллекторов новостей."""
from abc import ABC, abstractmethod
from typing import List
from models.news import NewsArticleCreate


class BaseCollector(ABC):
    """Базовый класс для всех коллекторов новостей."""
    
    def __init__(self, name: str):
        """
        Инициализация коллектора.
        
        Args:
            name: Название коллектора
        """
        self.name = name
    
    @abstractmethod
    def collect(self) -> List[NewsArticleCreate]:
        """
        Собрать новости.
        
        Returns:
            Список новостных статей
        """
        pass
    
    def filter_duplicates(
        self,
        articles: List[NewsArticleCreate],
        existing_urls: set
    ) -> List[NewsArticleCreate]:
        """
        Фильтрует дубликаты статей.
        
        Args:
            articles: Список статей
            existing_urls: Множество существующих URL
            
        Returns:
            Отфильтрованный список статей
        """
        return [
            article for article in articles
            if article.url not in existing_urls
        ]


