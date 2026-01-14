"""Коллектор новостей через RSS feeds."""
from datetime import datetime
from typing import List
import feedparser
from config import NEWS_SOURCES
from models.news import NewsArticleCreate
from collectors.base_collector import BaseCollector


class RSSCollector(BaseCollector):
    """Коллектор новостей через RSS каналы."""
    
    def __init__(self):
        """Инициализация RSS коллектора."""
        super().__init__("RSS")
        self.config = NEWS_SOURCES.get("rss_feeds", {})
    
    def collect(self) -> List[NewsArticleCreate]:
        """
        Собирает новости из RSS каналов.
        
        Returns:
            Список новостных статей
        """
        if not self.config.get("enabled"):
            print(f"⚠️  {self.name} коллектор отключен")
            return []
        
        articles = []
        feeds = self.config.get("feeds", [])
        
        for feed_url in feeds:
            print(f"🔍 Парсинг RSS канала: {feed_url}")
            
            try:
                feed = feedparser.parse(feed_url)
                
                if feed.bozo:
                    print(f"⚠️  Ошибка парсинга RSS: {feed_url}")
                    continue
                
                for entry in feed.entries:
                    try:
                        article = self._parse_entry(entry, feed.feed)
                        if article:
                            articles.append(article)
                    except Exception as e:
                        print(f"⚠️  Ошибка парсинга записи: {e}")
                        continue
                
                print(f"✅ Получено {len(feed.entries)} записей из канала")
                
            except Exception as e:
                print(f"❌ Ошибка чтения RSS канала {feed_url}: {e}")
                continue
        
        print(f"📰 Всего собрано {len(articles)} статей из {self.name}")
        return articles
    
    def _parse_entry(
        self,
        entry: feedparser.FeedParserDict,
        feed_info: feedparser.FeedParserDict
    ) -> NewsArticleCreate:
        """
        Парсит запись из RSS канала.
        
        Args:
            entry: Запись из RSS
            feed_info: Информация о канале
            
        Returns:
            Объект NewsArticleCreate или None
        """
        if not entry.get("link") or not entry.get("title"):
            return None
        
        # Получаем дату публикации
        published_date = datetime.now()
        if hasattr(entry, "published_parsed") and entry.published_parsed:
            published_date = datetime(*entry.published_parsed[:6])
        elif hasattr(entry, "updated_parsed") and entry.updated_parsed:
            published_date = datetime(*entry.updated_parsed[:6])
        
        # Собираем контент
        content_parts = []
        if entry.get("summary"):
            content_parts.append(entry.summary)
        if entry.get("content"):
            for content_item in entry.content:
                if content_item.get("value"):
                    content_parts.append(content_item["value"])
        
        content = "\n\n".join(content_parts) if content_parts else None
        
        # Получаем источник
        source = feed_info.get("title", "Unknown")
        
        return NewsArticleCreate(
            title=entry.title,
            url=entry.link,
            source=source,
            published_date=published_date,
            content=content,
        )


