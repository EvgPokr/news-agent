"""Конфигурация для News Agent."""
import os
from pathlib import Path
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

# Базовые настройки
BASE_DIR = Path(__file__).parent
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./news_agent.db")

# API ключи
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
NEWS_API_KEY = os.getenv("NEWS_API_KEY")

# Информация о компании
COMPANY_NAME = os.getenv("COMPANY_NAME", "EdTech Company")
COMPANY_FOCUS = os.getenv("COMPANY_FOCUS", "digital education, K-12 technology")

# Настройки сбора новостей
NEWS_SOURCES = {
    "newsapi": {
        "enabled": True,
        "keywords": [
            "school grant",
            "district grant",
            "education RFP",
            "K-12 funding",
            "ESSER funds",
            "Title I grant",
            "EdTech grant",
        ],
        "country": "us",
    },
    "rss_feeds": {
        "enabled": True,
        "feeds": [
            "https://www.k12dive.com/feeds/news/",
            "https://www.edsurge.com/news.rss",
            "https://www.educationnext.org/feed/",
        ],
    },
}

# Настройки AI
AI_MODEL = "gpt-4o-mini"
AI_TEMPERATURE = 0.3

# Критерии релевантности
RELEVANCE_CRITERIA = {
    "min_grant_amount": 10000,  # Минимальная сумма гранта в USD
    "relevant_keywords": [
        "digital learning",
        "technology",
        "computer",
        "software",
        "online",
        "virtual",
        "STEM",
        "coding",
        "programming",
        "edtech",
    ],
    "target_grades": ["K-12", "elementary", "middle school", "high school"],
}

# Настройки приоритизации
PRIORITY_WEIGHTS = {
    "grant_amount": 0.3,
    "tech_relevance": 0.4,
    "timeline_urgency": 0.2,
    "geographic_fit": 0.1,
}

# Лимиты
MAX_NEWS_PER_RUN = 100
MAX_DAYS_LOOKBACK = 30


