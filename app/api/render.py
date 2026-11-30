from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from playwright.async_api import async_playwright
from playwright_stealth import Stealth
from pydantic import HttpUrl
from contextlib import asynccontextmanager

playwright_instance = None
browser_instance = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global playwright_instance, browser_instance
    print("Запуск браузера Playwright...")
    playwright_instance = await async_playwright().start()
    browser_instance = await playwright_instance.chromium.launch(
        headless=True,
        args=["--no-sandbox", "--disable-setuid-sandbox"]
    )
    yield
    print("Закрытие браузера Playwright...")
    await browser_instance.close()
    await playwright_instance.stop()

app = FastAPI(title="Render API", lifespan=lifespan)

@app.get("/render", response_class=HTMLResponse, tags=["Браузер"])
async def render_page(url: HttpUrl):
    global browser_instance
    context = await browser_instance.new_context(
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        viewport={"width": 1920, "height": 1080}
    )
    page = await context.new_page()
    try:
        await Stealth().apply_stealth_async(page)
        await page.goto(str(url), timeout=60000, wait_until="domcontentloaded")
        await page.wait_for_timeout(8000)
        return await page.content()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка рендеринга: {str(e)}")
    finally:
        await context.close()