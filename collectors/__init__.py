"""Модули для сбора новостей."""
from collectors.news_api_collector import NewsAPICollector
from collectors.rss_collector import RSSCollector

__all__ = ["NewsAPICollector", "RSSCollector"]


