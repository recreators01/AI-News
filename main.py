import os
from datetime import datetime

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from apscheduler.schedulers.asyncio import AsyncIOScheduler # pyright: ignore[reportMissingTypeStubs]
from apscheduler.triggers.cron import CronTrigger # pyright: ignore[reportMissingTypeStubs]
from zoneinfo import ZoneInfo

from app.db import init_db, save_content, get_latest_content, add_subscriber, unsubscribe_by_token, get_active_subscribers
from app.services.news import fetch_top_headlines
from app.services.summarize import summarize_articles
from app.services.emailer import send_email_html


TZ = os.environ.get("APP_TZ", "Asia/Shanghai")
BASE_URL = os.environ.get("BASE_URL", "http://localhost:8000")


templates = Jinja2Templates(directory="app/templates")
scheduler = AsyncIOScheduler(timezone=ZoneInfo(TZ))


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    init_db()
    # schedule at 07:00 and 19:00 local time for multiple regions zh/en

    # regions = ["cn", "us", "jp", "gb", "in", "de", "fr", "au", "sg", "ca", "kr"]
    regions = ["cn"] # only generate CN for now
    mins = 0
    for r in regions:
        scheduler.add_job(lambda rr=r: run_generation(rr, "zh"), CronTrigger(hour=7, minute=mins))  # pyright: ignore[reportUnknownMemberType]
        scheduler.add_job(lambda rr=r: run_generation(rr, "en"), CronTrigger(hour=7, minute=mins+3))  # pyright: ignore[reportUnknownMemberType]
        scheduler.add_job(lambda rr=r: run_generation(rr, "zh"), CronTrigger(hour=19, minute=mins))  # pyright: ignore[reportUnknownMemberType]
        scheduler.add_job(lambda rr=r: run_generation(rr, "en"), CronTrigger(hour=19, minute=mins+3))  # pyright: ignore[reportUnknownMemberType]
        mins = (mins + 6) % 60
    scheduler.start()
    yield
    # Shutdown
    scheduler.shutdown()


app = FastAPI(title="AI News", lifespan=lifespan)
app.mount("/static", StaticFiles(directory="app/static"), name="static")


def run_generation(region: str, language: str) -> str:
    articles = fetch_top_headlines(region, language)
    html = summarize_articles(articles, language=language)
    save_content(region, language, html)
    # push to subscribers
    subscribers = get_active_subscribers(region, language)
    subject = f"AI News {region.upper()} {language.upper()} {datetime.now().strftime('%Y-%m-%d %H:%M')}"
    for sub in subscribers:
        unsub_url = f"{BASE_URL}/unsubscribe?token={sub['token']}"
        email_html = html + f"<hr><p style='font-size:12px;color:#666'>如果不想继续接收，请点击 <a href='{unsub_url}'>退订</a> / If you no longer wish to receive, click <a href='{unsub_url}'>Unsubscribe</a>.</p>"
        send_email_html(to=sub["email"], subject=subject, html=email_html)
    return html


@app.get("/", response_class=HTMLResponse)
async def index(request: Request, lang: str = "zh"):
    region = "cn"
    latest = get_latest_content(region, lang)
    return templates.TemplateResponse("index.html", {
        "request": request,
        "region": region,
        "lang": lang,
        "html": latest or "<p>暂无内容 / No content yet.</p>",
    })


@app.get("/region/{region}", response_class=HTMLResponse)
async def by_region(request: Request, region: str, lang: str = "zh"):
    # 允许通过查询参数覆盖地区选择（表单选择）
    qp_region = request.query_params.get("region")
    if qp_region:
        region = qp_region
    if region != "cn":
        # 展示提示，仍然渲染页面
        latest = None
    else:
        latest = get_latest_content(region, lang)
    return templates.TemplateResponse("index.html", {
        "request": request,
        "region": region,
        "lang": lang,
        "html": latest or "<p>当前仅生成中国地区内容 / Currently generating CN only.</p>",
    })


@app.post("/subscribe")
async def subscribe(email: str = Form(...), region: str = Form("cn"), lang: str = Form("zh")):
    _ = add_subscriber(email=email, region=region, language=lang)
    # 可选：发送欢迎邮件
    return RedirectResponse(url=f"/region/{region}?lang={lang}", status_code=303)


@app.get("/unsubscribe")
async def unsubscribe(token: str):
    ok = unsubscribe_by_token(token)
    if not ok:
        raise HTTPException(status_code=404, detail="无法退订，该链接无效")
    return HTMLResponse("<p>已退订 / Unsubscribed.</p>")


@app.get("/generate")
async def generate(region: str = "cn", lang: str = "zh"):
    html = run_generation(region, lang)
    return HTMLResponse(html)


def run():
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

def main():
    print("Hello from ai-news!")


if __name__ == "__main__":
    main()
