from fastapi import FastAPI, HTTPException, Query, Depends
from sqlalchemy.orm import Session
import hashlib
from typing import Optional

from app.core.models import Source, News
from app.core.database import get_sources_db, get_news_db

app = FastAPI(title="Data API")


# --- ДОМЕНЫ ---

@app.get("/domains", tags=["Домены"])
def list_domains(sources_db: Session = Depends(get_sources_db)):
    """Возвращает список всех доменов."""
    return sources_db.query(Source).all()


@app.get("/domains/search", tags=["Домены"])
def search_domain(
        query: str = Query(..., description="ID, домен или ссылка"),
        sources_db: Session = Depends(get_sources_db)
):
    """Ищет ОДИН домен по ID, домену или ссылке."""
    clean_query = query.replace('https://', '').replace('http://', '').strip('/')

    if clean_query.isdigit():
        source_info = sources_db.query(Source).filter(Source.id == int(clean_query)).first()
    else:
        source_info = sources_db.query(Source).filter(Source.domain == clean_query).first()

    if not source_info:
        raise HTTPException(status_code=404, detail=f"Источник '{query}' не найден")
    return source_info


# --- НОВОСТИ ---

@app.get("/news", tags=["Новости"])
def news_by_domain(
        source_id: int = Query(..., description="ID домена"),
        limit: int = Query(10, ge=1, le=100),
        offset: int = Query(0, ge=0),
        news_db: Session = Depends(get_news_db)
):
    """Возвращает список новостей по ID домена с пагинацией (без текста)."""
    # В SQLAlchemy можно использовать .offset() и .limit()
    news_list = news_db.query(News).filter(News.source_id == source_id).order_by(News.published_date.desc()).offset(
        offset).limit(limit).all()

    return [
        {"id": n.id, "title": n.title, "url": n.url, "published_date": n.published_date}
        for n in news_list
    ]


@app.get("/news/by-url", tags=["Новости"])
def news_by_url(
        url: str = Query(..., description="Точная ссылка на новость"),
        news_db: Session = Depends(get_news_db)
):
    """Возвращает одну новость со всем текстом по её ссылке."""
    url_hash = hashlib.sha256(url.encode('utf-8')).hexdigest()
    result = news_db.query(News).filter(News.url_hash == url_hash).first()

    if not result:
        raise HTTPException(status_code=404, detail="Новость не найдена")
    return result