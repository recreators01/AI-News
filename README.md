AI News 项目

概述
- 使用 GNews（Google News 非官方接口）拉取中国热点头条；
- 使用 Gemini 模型（默认 gemini-2.5-flash，可通过环境变量切换）进行中英摘要并生成网页；
- 提供订阅邮箱推送与退订；
- 每天 07:00 与 19:00 定时生成 CN 的中文与英文内容，并推送给相应订阅者。

环境变量
- GOOGLE_API_KEY: Gemini API 密钥
- GEMINI_MODEL: 可选，默认 gemini-2.5-flash（如你有更高版本如 gemini-3-flash，可设置该值）
- APP_TZ: 可选，默认 Asia/Shanghai
- BASE_URL: 用于邮件退订链接，默认 http://localhost:8000
- SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASS, SMTP_FROM: 邮件推送 SMTP 配置
- DB_PATH: 可选，SQLite 文件路径，默认 ai_news.db

安装与运行
1) 安装依赖（建议使用虚拟环境）：
```bash
uv sync
```

2) 启动开发服务：
```bash
export GOOGLE_API_KEY=KEY
export SMTP_HOST=smtp.example.com
export SMTP_PORT=PORT
export SMTP_USER=you@example.com
export SMTP_PASS=yourpassword
export SMTP_FROM=AI News <you@example.com>
export BASE_URL=http://localhost:8000
uv run uvicorn main:app --reload --port 8000
```

访问 http://localhost:8000 即可查看。订阅后，当定时任务生成新内容时会推送邮件（包含退订按钮）。

手动生成（用于测试）
- 生成并展示中文：/generate?region=cn&lang=zh

注意事项
- 目前仅生成中国（cn）地区的中英内容；页面提供地区与语言切换，但其它地区仅占位。
- 邮件功能需要正确配置 SMTP；生产环境建议使用可靠的邮件服务（如 SendGrid/Mailgun）。
- 如果能使用更高版本的 Gemini 模型，可设置 GEMINI_MODEL 环境变量（例如 gemini-3-flash）。

