"""Скрипт для обработки необработанных статей."""
from database import SessionLocal
from models.news import NewsArticle
from agents import RelevanceAnalyzer, DataEnricher, OpportunityScorer
from models.news import GrantOpportunity

def process_unprocessed_articles():
    """Обрабатывает необработанные статьи из базы данных."""
    db = SessionLocal()
    
    # Инициализируем агентов
    print("🤖 Инициализация агентов...")
    relevance_analyzer = RelevanceAnalyzer()
    data_enricher = DataEnricher()
    opportunity_scorer = OpportunityScorer()
    
    # Получаем необработанные статьи
    unprocessed = db.query(NewsArticle).filter(
        NewsArticle.processed == False
    ).all()
    
    print(f"\n📊 Найдено необработанных статей: {len(unprocessed)}\n")
    
    opportunities_created = 0
    
    for i, article in enumerate(unprocessed, 1):
        print(f"🔍 Обработка {i}/{len(unprocessed)}: {article.title[:60]}...")
        
        try:
            # Шаг 1: Анализ релевантности
            relevance_data = relevance_analyzer.analyze(article)
            article.processed = True
            article.is_relevant = relevance_data.get("is_relevant", False)
            
            if not article.is_relevant:
                print(f"   ⏭️  Не релевантна")
                db.commit()
                continue
            
            print(f"   ✅ Релевантна! (уверенность: {relevance_data.get('confidence', 0)}%)")
            
            # Шаг 2: Обогащение данных
            enriched_data = data_enricher.enrich(article, relevance_data)
            
            if not enriched_data or not enriched_data.get("organization_name"):
                print(f"   ⚠️  Недостаточно данных")
                db.commit()
                continue
            
            # Шаг 3: Оценка приоритета
            scoring_data = opportunity_scorer.score(enriched_data, relevance_data)
            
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
            opportunities_created += 1
            
            priority_emoji = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(
                opportunity.priority_level, "⚪"
            )
            print(f"   🎯 Создана возможность {priority_emoji} {opportunity.priority_level.upper()}")
            print(f"      Организация: {opportunity.organization_name}")
            print(f"      Оценка: {opportunity.relevance_score:.1f}/100")
            
        except Exception as e:
            print(f"   ❌ Ошибка: {e}")
            article.processed = True
            db.commit()
            continue
    
    db.close()
    
    print(f"\n✅ Обработка завершена!")
    print(f"📊 Создано возможностей: {opportunities_created}")

if __name__ == "__main__":
    process_unprocessed_articles()

