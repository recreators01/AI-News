import os
from google import genai

GEMINI_API_KEY = os.environ.get("GOOGLE_API_KEY", "")
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")


def _setup():
    if not GEMINI_API_KEY:
        raise RuntimeError("GOOGLE_API_KEY 未设置")
    return genai.Client(api_key=GEMINI_API_KEY)


def summarize_articles(articles: list[dict[str, str]], language: str = "zh") -> str:
    import json
    client = _setup()
    intro = "请使用简体中文输出所有文本" if language == "zh" else "In English"
    prompt = (
        f"{intro}。你是一个自动化新闻分析与报告生成引擎。\n\n"

        "【唯一任务】\n"
        "将提供的新闻数据按主题分类，并生成一份可直接嵌入网页的 HTML 新闻报告。\n\n"

        "【严格输出规则】\n"
        "- 只输出 HTML 内容片段\n"
        "- 不得输出任何解释、前言、总结、注释或提示语\n"
        "- 不得使用 Markdown\n"
        "- 不得包含 <html>、<head>、<body>\n"
        "- 输出结果必须可以直接插入到现有页面中使用\n"
        "- 每条新闻摘要最多 2~3 句话，突出核心信息\n\n"

        "【HTML 结构规范（必须严格遵守）】\n"
        "<section class=\"news-report\">\n"
        "  <section class=\"category\">\n"
        "    <h2>主题名称</h2>\n"
        "    <ul>\n"
        "      <li>\n"
        "        <a href=\"原文链接\" target=\"_blank\">新闻标题</a>\n"
        "        <span class=\"source\">（来源）</span>\n"
        "        <span class=\"time\"> 时间</span>\n"
        "        <p class=\"summary\">新闻摘要内容（最多 2~3 句话）</p>\n"
        "      </li>\n"
        "    </ul>\n"
        "  </section>\n"
        "</section>\n\n"

        "【内容要求】\n"
        "- 按新闻主题自动分组（如：国内要闻、国际焦点、经济民生、文化娱乐、体育赛事、天气预警）\n"
        "- 每个主题最多 5 条新闻\n"
        "- 对每条新闻，使用提供的全文生成 2~3 句摘要\n"
        "- 不得编造、推测或补充不存在的信息\n"
        "- 避免重复描述，保持简洁、明了\n\n"

        "【新闻原始数据（JSON，每条包含 title、source、url、time、content）】\n"
    )


    resp = client.models.generate_content( # pyright: ignore[reportUnknownMemberType]
        model=GEMINI_MODEL,
        contents=prompt + json.dumps(articles, ensure_ascii=False)
    )
    html = resp.text if hasattr(resp, "text") else str(resp)
    # 兜底：如果生成为空
    if not html or "<" not in html:
        # 简单拼接
        items: list[str] = []
        for a in articles[:10]:
            title = a.get("title", "")
            url = a.get("url", "")
            source = a.get("source", "")
            items.append(f"<li><a href='{url}' target='_blank'>{title}</a> — {source}</li>")
        html = "<h2>Top Headlines</h2><ul>" + "".join(items) + "</ul>"
        if language == "zh":
            html = html.replace("Top Headlines", "中国热点头条")
    return html
