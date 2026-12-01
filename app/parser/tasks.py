import hashlib
from app.core.db import get_connection, url_exists, save_news_one


def parse_single_url(source_id, title, url, use_browser):
    """Задача для воркера: спарсить одну новость по URL."""
    print(f"⏳ Воркер начал обработку: {url[:60]}")

    # Импорт внутри функции, чтобы не было циклического импорта
    from app.parser.main import fetch_html, extract_article

    db = get_connection('news')
    if db is None:
        return False
    cursor = db.cursor()

    try:
        url_hash = hashlib.sha256(url.encode('utf-8')).hexdigest()
        if url_exists(cursor, url_hash):
            print(f"  ⏭️ Уже в базе: {url[:60]}")
            return False

        # Скачиваем HTML (через requests или Playwright API)
        html = fetch_html(url, use_browser)
        if not html:
            return False

        # Извлекаем текст
        content, published_date = extract_article(html)
        if not content:
            return False

        # Сохраняем в базу
        success = save_news_one(cursor, db, source_id, title, url, url_hash, content, published_date)
        if success:
            print(f"  ✅ Сохранено в БД: {title[:40]}")
        return success
    finally:
        cursor.close()
        db.close()