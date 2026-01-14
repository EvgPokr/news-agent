"""Коллектор новостей через News API."""
from datetime import datetime, timedelta
from typing import List
import requests
from config import NEWS_API_KEY, NEWS_SOURCES, MAX_DAYS_LOOKBACK
from models.news import NewsArticleCreate
from collectors.base_collector import BaseCollector


class NewsAPICollector(BaseCollector):
    """Коллектор новостей через News API."""
    
    def __init__(self):
        """Инициализация News API коллектора."""
        super().__init__("NewsAPI")
        self.api_key = NEWS_API_KEY
        self.base_url = "https://newsapi.org/v2/everything"
        self.config = NEWS_SOURCES.get("newsapi", {})
    
    def collect(self) -> List[NewsArticleCreate]:
        """
        Собирает новости из News API.
        
        Returns:
            Список новостных статей
        """
        if not self.config.get("enabled") or not self.api_key:
            print(f"⚠️  {self.name} отключен или отсутствует API ключ")
            return []
        
        articles = []
        keywords = self.config.get("keywords", [])
        
        # Дата начала поиска
        from_date = datetime.now() - timedelta(days=MAX_DAYS_LOOKBACK)
        
        for keyword in keywords:
            print(f"🔍 Поиск новостей по ключу: {keyword}")
            
            try:
                params = {
                    "q": keyword,
                    "language": "en",
                    "sortBy": "publishedAt",
                    "from": from_date.isoformat(),
                    "apiKey": self.api_key,
                    "pageSize": 100,
                }
                
                response = requests.get(self.base_url, params=params, timeout=30)
                response.raise_for_status()
                
                data = response.json()
                
                if data.get("status") == "ok":
                    for item in data.get("articles", []):
                        try:
                            article = self._parse_article(item)
                            if article:
                                articles.append(article)
                        except Exception as e:
                            print(f"⚠️  Ошибка парсинга статьи: {e}")
                            continue
                    
                    print(f"✅ Найдено {len(data.get('articles', []))} статей по '{keyword}'")
                else:
                    print(f"⚠️  Ошибка API: {data.get('message')}")
                    
            except requests.exceptions.RequestException as e:
                print(f"❌ Ошибка запроса для '{keyword}': {e}")
                continue
        
        print(f"📰 Всего собрано {len(articles)} статей из {self.name}")
        return articles
    
    def _parse_article(self, item: dict) -> NewsArticleCreate:
        """
        Парсит статью из ответа API.
        
        Args:
            item: Элемент из ответа API
            
        Returns:
            Объект NewsArticleCreate или None
        """
        if not item.get("url") or not item.get("title"):
            return None
        
        # Парсим дату публикации
        published_at = item.get("publishedAt")
        if published_at:
            published_date = datetime.fromisoformat(
                published_at.replace("Z", "+00:00")
            )
        else:
            published_date = datetime.now()
        
        # Собираем контент
        content_parts = []
        if item.get("description"):
            content_parts.append(item["description"])
        if item.get("content"):
            content_parts.append(item["content"])
        
        content = "\n\n".join(content_parts) if content_parts else None
        
        return NewsArticleCreate(
            title=item["title"],
            url=item["url"],
            source=item.get("source", {}).get("name", "Unknown"),
            published_date=published_date,
            content=content,
        )


