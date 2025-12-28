from typing import TypedDict, NotRequired, Any, cast
from gnews import GNews # pyright: ignore[reportMissingTypeStubs]


class GNewsArticle(TypedDict, total=False):
    title: str
    description: str
    url: str
    publisher: NotRequired[dict[str, str]]
    publishedAt: str
    published_date: str  # library sometimes uses "published date"


REGION_MAP: dict[str, str] = {
    "cn": "CN", "us": "US", "jp": "JP", "gb": "GB", "in": "IN",
    "de": "DE", "fr": "FR", "au": "AU", "sg": "SG", "ca": "CA", "kr": "KR"
}


def fetch_top_headlines(region: str, language: str) -> list[dict[str, str]]:
    country = REGION_MAP.get((region or "").lower(), "CN")
    lang_code = "zh" if language == "zh" else "en"
    google_news = cast(Any, GNews(language=lang_code, country=country, max_results=50))
    raw: Any = google_news.get_top_news() or []
    articles_raw: list[dict[str, Any]] = []
    if isinstance(raw, list):
        raw_list = cast(list[Any], raw)
        for item in raw_list:
            if isinstance(item, dict):
                articles_raw.append(cast(dict[str, Any], item))
    articles: list[GNewsArticle] = [cast(GNewsArticle, a) for a in articles_raw]
    cleaned: list[dict[str, str]] = []
    for a in articles:
        publisher = a.get("publisher")
        source = publisher.get("title", "") if isinstance(publisher, dict) else ""
        cleaned.append({
            "title": a.get("title", ""),
            "description": a.get("description", ""),
            "url": a.get("url", ""),
            "source": source,
            "publishedAt": a.get("published date", "") or a.get("publishedAt", ""),
        })
    return cleaned