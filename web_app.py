"""Веб-приложение для просмотра найденных возможностей."""
from fastapi import FastAPI, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import desc
from sqlalchemy.orm import Session
from typing import List, Optional
from database import get_db, init_db
from models.news import GrantOpportunity, NewsArticle
import uvicorn


# Инициализация FastAPI
app = FastAPI(
    title="News Agent Dashboard",
    description="Дашборд для просмотра найденных грантовых возможностей"
)

# Инициализация БД при запуске
@app.on_event("startup")
async def startup_event():
    """Инициализация при запуске."""
    init_db()

# Templates
templates = Jinja2Templates(directory="web/templates")


@app.get("/", response_class=HTMLResponse)
async def home(
    request: Request,
    priority: Optional[str] = None,
    state: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Главная страница с списком возможностей."""
    # Базовый запрос
    query = db.query(GrantOpportunity)
    
    # Фильтрация по приоритету
    if priority:
        query = query.filter(GrantOpportunity.priority_level == priority)
    
    # Фильтрация по штату
    if state:
        query = query.filter(GrantOpportunity.state == state)
    
    # Сортировка по дате создания (новые первые)
    opportunities = query.order_by(desc(GrantOpportunity.created_at)).limit(100).all()
    
    # Получаем уникальные штаты для фильтра
    states = db.query(GrantOpportunity.state).distinct().all()
    states = [s[0] for s in states if s[0]]
    
    # Статистика
    stats = {
        "total": db.query(GrantOpportunity).count(),
        "high": db.query(GrantOpportunity).filter(
            GrantOpportunity.priority_level == "high"
        ).count(),
        "medium": db.query(GrantOpportunity).filter(
            GrantOpportunity.priority_level == "medium"
        ).count(),
        "low": db.query(GrantOpportunity).filter(
            GrantOpportunity.priority_level == "low"
        ).count(),
        "contacted": db.query(GrantOpportunity).filter(
            GrantOpportunity.contacted == True
        ).count(),
    }
    
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "opportunities": opportunities,
            "states": sorted(states),
            "stats": stats,
            "selected_priority": priority,
            "selected_state": state,
        }
    )


@app.get("/opportunity/{opportunity_id}", response_class=HTMLResponse)
async def opportunity_detail(
    request: Request,
    opportunity_id: int,
    db: Session = Depends(get_db)
):
    """Детальная страница возможности."""
    opportunity = db.query(GrantOpportunity).filter(
        GrantOpportunity.id == opportunity_id
    ).first()
    
    if not opportunity:
        return HTMLResponse("Возможность не найдена", status_code=404)
    
    # Получаем оригинальную статью
    article = db.query(NewsArticle).filter(
        NewsArticle.id == opportunity.news_article_id
    ).first()
    
    return templates.TemplateResponse(
        "detail.html",
        {
            "request": request,
            "opportunity": opportunity,
            "article": article,
        }
    )


@app.post("/opportunity/{opportunity_id}/mark-contacted")
async def mark_contacted(
    opportunity_id: int,
    db: Session = Depends(get_db)
):
    """Отметить возможность как обработанную."""
    opportunity = db.query(GrantOpportunity).filter(
        GrantOpportunity.id == opportunity_id
    ).first()
    
    if opportunity:
        opportunity.contacted = not opportunity.contacted
        db.commit()
        return {"success": True, "contacted": opportunity.contacted}
    
    return {"success": False, "error": "Opportunity not found"}


@app.get("/api/stats")
async def get_stats(db: Session = Depends(get_db)):
    """API для получения статистики."""
    total_opportunities = db.query(GrantOpportunity).count()
    total_articles = db.query(NewsArticle).count()
    
    return {
        "total_opportunities": total_opportunities,
        "total_articles": total_articles,
        "by_priority": {
            "high": db.query(GrantOpportunity).filter(
                GrantOpportunity.priority_level == "high"
            ).count(),
            "medium": db.query(GrantOpportunity).filter(
                GrantOpportunity.priority_level == "medium"
            ).count(),
            "low": db.query(GrantOpportunity).filter(
                GrantOpportunity.priority_level == "low"
            ).count(),
        },
        "contacted": db.query(GrantOpportunity).filter(
            GrantOpportunity.contacted == True
        ).count(),
    }


if __name__ == "__main__":
    import os
    
    port = int(os.getenv("PORT", 8000))
    
    print("🌐 Starting web interface...")
    print(f"📍 Open in browser: http://localhost:{port}")
    print("Press Ctrl+C to stop\n")
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=port,
        log_level="info"
    )


