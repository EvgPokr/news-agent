"""Модели данных для новостей и возможностей."""
from datetime import datetime
from typing import Optional, List
from enum import Enum
from pydantic import BaseModel, Field
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Boolean, JSON
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class RelevanceLevel(str, Enum):
    """Уровень релевантности."""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    NOT_RELEVANT = "not_relevant"


class NewsArticle(Base):
    """Модель новостной статьи."""
    __tablename__ = "news_articles"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    url = Column(String, unique=True, nullable=False, index=True)
    source = Column(String, nullable=False)
    published_date = Column(DateTime, nullable=False)
    content = Column(Text)
    collected_at = Column(DateTime, default=datetime.utcnow)
    processed = Column(Boolean, default=False)
    is_relevant = Column(Boolean, default=False)


class GrantOpportunity(Base):
    """Модель выявленной возможности гранта."""
    __tablename__ = "grant_opportunities"

    id = Column(Integer, primary_key=True, index=True)
    
    # Ссылка на статью
    news_article_id = Column(Integer, nullable=False)
    article_url = Column(String, nullable=False)
    article_title = Column(String)
    
    # Информация об организации
    organization_name = Column(String, nullable=False)
    organization_type = Column(String)  # school, district, etc.
    state = Column(String)
    city = Column(String)
    
    # Детали гранта
    grant_name = Column(String)
    grant_amount = Column(Float)
    funding_source = Column(String)
    grant_purpose = Column(Text)
    technology_focus = Column(Text)
    
    # Контактная информация
    contact_info = Column(JSON)  # emails, phones, websites
    
    # Оценка возможности
    relevance_score = Column(Float)  # 0-100
    priority_level = Column(String)  # high, medium, low
    ai_reasoning = Column(Text)
    
    # Дополнительные данные
    deadline = Column(DateTime, nullable=True)
    keywords = Column(JSON)
    
    # Метаданные
    created_at = Column(DateTime, default=datetime.utcnow)
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    contacted = Column(Boolean, default=False)
    notes = Column(Text)


# Pydantic модели для валидации

class NewsArticleCreate(BaseModel):
    """Схема создания новостной статьи."""
    title: str
    url: str
    source: str
    published_date: datetime
    content: Optional[str] = None


class GrantOpportunityData(BaseModel):
    """Схема данных о возможности гранта."""
    organization_name: str
    organization_type: Optional[str] = None
    state: Optional[str] = None
    city: Optional[str] = None
    grant_name: Optional[str] = None
    grant_amount: Optional[float] = None
    funding_source: Optional[str] = None
    grant_purpose: Optional[str] = None
    technology_focus: Optional[str] = None
    contact_info: Optional[dict] = None
    deadline: Optional[datetime] = None
    keywords: Optional[List[str]] = None
    relevance_score: float = Field(ge=0, le=100)
    priority_level: RelevanceLevel
    ai_reasoning: str


class OpportunityWithArticle(BaseModel):
    """Возможность с данными статьи."""
    opportunity: GrantOpportunityData
    article_title: str
    article_url: str
    article_published: datetime
    
    class Config:
        """Настройки Pydantic модели."""
        from_attributes = True


