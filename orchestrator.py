"""Оркестратор для координации работы всех агентов."""
from datetime import datetime
from typing import List
from sqlalchemy.orm import Session
from collectors import NewsAPICollector, RSSCollector
from agents import RelevanceAnalyzer, DataEnricher, OpportunityScorer
from models.news import NewsArticle, GrantOpportunity
from database import get_db


class NewsAgentOrchestrator:
    """Оркестратор для управления процессом сбора и анализа новостей."""
    
    def __init__(self):
        """Инициализация оркестратора."""
        self.collectors = [
            NewsAPICollector(),
            RSSCollector(),
        ]
        
        self.relevance_analyzer = RelevanceAnalyzer()
        self.data_enricher = DataEnricher()
        self.opportunity_scorer = OpportunityScorer()
        
        print("🤖 News Agent Orchestrator инициализирован")
    
    def run(self, db: Session) -> dict:
        """
        Запускает полный цикл сбора и анализа новостей.
        
        Args:
            db: Сессия базы данных
            
        Returns:
            Статистика выполнения
        """
        stats = {
            "articles_collected": 0,
            "articles_processed": 0,
            "opportunities_found": 0,
            "high_priority": 0,
            "medium_priority": 0,
            "low_priority": 0,
        }
        
        print("\n" + "="*60)
        print("🚀 ЗАПУСК NEWS AGENT")
        print("="*60 + "\n")
        
        # Шаг 1: Сбор новостей
        print("📰 ШАГ 1: Сбор новостей")
        print("-" * 60)
        articles = self._collect_news(db)
        stats["articles_collected"] = len(articles)
        print(f"✅ Собрано новых статей: {len(articles)}\n")
        
        if not articles:
            print("ℹ️  Новых статей не найдено. Завершение работы.\n")
            return stats
        
        # Шаг 2: Анализ релевантности
        print("🔍 ШАГ 2: Анализ релевантности")
        print("-" * 60)
        relevant_articles = self._analyze_relevance(db, articles)
        stats["articles_processed"] = len(articles)
        print(f"✅ Найдено релевантных статей: {len(relevant_articles)}\n")
        
        if not relevant_articles:
            print("ℹ️  Релевантных статей не найдено. Завершение работы.\n")
            return stats
        
        # Шаг 3: Обогащение данных и оценка
        print("💎 ШАГ 3: Обогащение данных и оценка возможностей")
        print("-" * 60)
        opportunities = self._process_opportunities(db, relevant_articles)
        stats["opportunities_found"] = len(opportunities)
        
        # Подсчет приоритетов
        for opp in opportunities:
            priority = opp.priority_level
            if priority == "high":
                stats["high_priority"] += 1
            elif priority == "medium":
                stats["medium_priority"] += 1
            else:
                stats["low_priority"] += 1
        
        print(f"✅ Создано возможностей: {len(opportunities)}")
        print(f"   🔴 Высокий приоритет: {stats['high_priority']}")
        print(f"   🟡 Средний приоритет: {stats['medium_priority']}")
        print(f"   🟢 Низкий приоритет: {stats['low_priority']}\n")
        
        # Финал
        print("="*60)
        print("✅ РАБОТА ЗАВЕРШЕНА")
        print("="*60 + "\n")
        
        return stats
    
    def _collect_news(self, db: Session) -> List[NewsArticle]:
        """
        Собирает новости из всех источников.
        
        Args:
            db: Сессия базы данных
            
        Returns:
            Список новых статей
        """
        # Получаем существующие URL для фильтрации дубликатов
        existing_urls = {
            article.url for article in db.query(NewsArticle.url).all()
        }
        
        all_articles = []
        
        for collector in self.collectors:
            try:
                articles = collector.collect()
                
                # Фильтруем дубликаты
                new_articles = collector.filter_duplicates(articles, existing_urls)
                
                # Сохраняем в БД
                for article_data in new_articles:
                    article = NewsArticle(**article_data.model_dump())
                    db.add(article)
                    all_articles.append(article)
                    existing_urls.add(article.url)
                
                db.commit()
                
            except Exception as e:
                print(f"❌ Ошибка в коллекторе {collector.name}: {e}")
                db.rollback()
                continue
        
        return all_articles
    
    def _analyze_relevance(
        self,
        db: Session,
        articles: List[NewsArticle]
    ) -> List[tuple]:
        """
        Анализирует релевантность статей.
        
        Args:
            db: Сессия базы данных
            articles: Список статей для анализа
            
        Returns:
            Список кортежей (статья, данные_релевантности)
        """
        relevant_articles = []
        
        for i, article in enumerate(articles, 1):
            print(f"   Анализ {i}/{len(articles)}: {article.title[:60]}...")
            
            try:
                # Анализируем релевантность
                relevance_data = self.relevance_analyzer.analyze(article)
                
                # Обновляем статью
                article.processed = True
                article.is_relevant = relevance_data.get("is_relevant", False)
                
                if article.is_relevant:
                    confidence = relevance_data.get("confidence", 0)
                    print(f"      ✅ Релевантна (уверенность: {confidence}%)")
                    relevant_articles.append((article, relevance_data))
                else:
                    print(f"      ⏭️  Не релевантна")
                
                db.commit()
                
            except Exception as e:
                print(f"      ❌ Ошибка анализа: {e}")
                article.processed = True
                db.commit()
                continue
        
        return relevant_articles
    
    def _process_opportunities(
        self,
        db: Session,
        relevant_articles: List[tuple]
    ) -> List[GrantOpportunity]:
        """
        Обрабатывает релевантные статьи и создает возможности.
        
        Args:
            db: Сессия базы данных
            relevant_articles: Список кортежей (статья, данные_релевантности)
            
        Returns:
            Список созданных возможностей
        """
        opportunities = []
        
        for i, (article, relevance_data) in enumerate(relevant_articles, 1):
            print(f"   Обработка {i}/{len(relevant_articles)}: {article.title[:60]}...")
            
            try:
                # Обогащаем данные
                enriched_data = self.data_enricher.enrich(article, relevance_data)
                
                if not enriched_data or not enriched_data.get("organization_name"):
                    print(f"      ⚠️  Недостаточно данных для создания возможности")
                    continue
                
                # Оцениваем приоритет
                scoring_data = self.opportunity_scorer.score(
                    enriched_data,
                    relevance_data
                )
                
                # Создаем возможность
                opportunity = GrantOpportunity(
                    news_article_id=article.id,
                    article_url=article.url,
                    article_title=article.title,
                    organization_name=enriched_data.get("organization_name"),
                    organization_type=enriched_data.get("organization_type"),
                    state=enriched_data.get("state"),
                    city=enriched_data.get("city"),
                    grant_name=enriched_data.get("grant_name"),
                    grant_amount=enriched_data.get("grant_amount"),
                    funding_source=enriched_data.get("funding_source"),
                    grant_purpose=enriched_data.get("grant_purpose"),
                    technology_focus=enriched_data.get("technology_focus"),
                    contact_info=enriched_data.get("contact_info"),
                    deadline=enriched_data.get("deadline"),
                    keywords=enriched_data.get("keywords", []),
                    relevance_score=scoring_data.get("overall_score", 0),
                    priority_level=scoring_data.get("priority_level", "low"),
                    ai_reasoning=scoring_data.get("reasoning", ""),
                )
                
                db.add(opportunity)
                db.commit()
                
                opportunities.append(opportunity)
                
                priority_emoji = {
                    "high": "🔴",
                    "medium": "🟡",
                    "low": "🟢",
                }.get(opportunity.priority_level, "⚪")
                
                print(f"      ✅ Создана возможность {priority_emoji} {opportunity.priority_level.upper()}")
                print(f"         Организация: {opportunity.organization_name}")
                print(f"         Оценка: {opportunity.relevance_score:.1f}/100")
                
            except Exception as e:
                print(f"      ❌ Ошибка обработки: {e}")
                db.rollback()
                continue
        
        return opportunities


