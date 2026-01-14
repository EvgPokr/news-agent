"""Скрипт для быстрого просмотра статистики."""
from datetime import datetime, timedelta
from database import SessionLocal
from models.news import GrantOpportunity, NewsArticle


def print_stats():
    """Выводит статистику по собранным данным."""
    db = SessionLocal()
    
    try:
        print("\n" + "="*60)
        print("📊 СТАТИСТИКА NEWS AGENT")
        print("="*60 + "\n")
        
        # Общая статистика
        total_articles = db.query(NewsArticle).count()
        processed_articles = db.query(NewsArticle).filter(
            NewsArticle.processed == True
        ).count()
        relevant_articles = db.query(NewsArticle).filter(
            NewsArticle.is_relevant == True
        ).count()
        
        print(f"📰 Новостные статьи:")
        print(f"   Всего собрано:    {total_articles}")
        print(f"   Обработано:       {processed_articles}")
        print(f"   Релевантных:      {relevant_articles}")
        if total_articles > 0:
            print(f"   % релевантных:    {(relevant_articles/total_articles*100):.1f}%")
        print()
        
        # Статистика возможностей
        total_opportunities = db.query(GrantOpportunity).count()
        high_priority = db.query(GrantOpportunity).filter(
            GrantOpportunity.priority_level == "high"
        ).count()
        medium_priority = db.query(GrantOpportunity).filter(
            GrantOpportunity.priority_level == "medium"
        ).count()
        low_priority = db.query(GrantOpportunity).filter(
            GrantOpportunity.priority_level == "low"
        ).count()
        contacted = db.query(GrantOpportunity).filter(
            GrantOpportunity.contacted == True
        ).count()
        
        print(f"🎯 Возможности для аутрича:")
        print(f"   Всего найдено:    {total_opportunities}")
        print(f"   🔴 Высокий:       {high_priority}")
        print(f"   🟡 Средний:       {medium_priority}")
        print(f"   🟢 Низкий:        {low_priority}")
        print(f"   ✅ Обработано:    {contacted}")
        if total_opportunities > 0:
            print(f"   % обработано:     {(contacted/total_opportunities*100):.1f}%")
        print()
        
        # Статистика по штатам
        states = db.query(
            GrantOpportunity.state,
            db.func.count(GrantOpportunity.id)
        ).filter(
            GrantOpportunity.state != None
        ).group_by(
            GrantOpportunity.state
        ).order_by(
            db.func.count(GrantOpportunity.id).desc()
        ).limit(10).all()
        
        if states:
            print(f"📍 Топ-10 штатов:")
            for state, count in states:
                print(f"   {state}: {count}")
            print()
        
        # Средняя сумма грантов
        avg_grant = db.query(
            db.func.avg(GrantOpportunity.grant_amount)
        ).filter(
            GrantOpportunity.grant_amount != None
        ).scalar()
        
        max_grant = db.query(
            db.func.max(GrantOpportunity.grant_amount)
        ).filter(
            GrantOpportunity.grant_amount != None
        ).scalar()
        
        if avg_grant:
            print(f"💰 Суммы грантов:")
            print(f"   Средняя:          ${avg_grant:,.0f}")
            if max_grant:
                print(f"   Максимальная:     ${max_grant:,.0f}")
            print()
        
        # Последние добавленные
        recent = db.query(GrantOpportunity).order_by(
            GrantOpportunity.created_at.desc()
        ).limit(5).all()
        
        if recent:
            print(f"🆕 Последние 5 возможностей:")
            for opp in recent:
                priority_emoji = {
                    "high": "🔴",
                    "medium": "🟡",
                    "low": "🟢",
                }.get(opp.priority_level, "⚪")
                
                print(f"   {priority_emoji} {opp.organization_name[:50]}")
                print(f"      {opp.created_at.strftime('%Y-%m-%d %H:%M')}")
            print()
        
        # Активность за последние дни
        today = datetime.now().date()
        last_7_days = today - timedelta(days=7)
        
        recent_articles = db.query(NewsArticle).filter(
            NewsArticle.collected_at >= last_7_days
        ).count()
        
        recent_opportunities = db.query(GrantOpportunity).filter(
            GrantOpportunity.created_at >= last_7_days
        ).count()
        
        print(f"📅 Активность за последние 7 дней:")
        print(f"   Собрано статей:       {recent_articles}")
        print(f"   Найдено возможностей: {recent_opportunities}")
        print()
        
        print("="*60)
        print("\n💡 Совет: Откройте веб-интерфейс для просмотра деталей:")
        print("   python web_app.py\n")
        
    finally:
        db.close()


if __name__ == "__main__":
    print_stats()


