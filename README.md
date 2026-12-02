# My Blog

<p align="center">功能完整、开箱即用的个人博客系统：<b>Django + Vue 3</b> 前后端分离，<b>一条 Docker 命令部署</b></p>

[![CI](https://github.com/Tzhiqing-AI/my-blog/actions/CI/badge.svg)](https://github.com/Tzhiqing-AI/my-blog/actions)
[![Python](https://img.shields.io/badge/Python-3.12-blue)]()
[![Vue](https://img.shields.io/badge/Vue-3.4+41b883)]()
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

一个为"认真写博客"准备的后端 + 前端 + 管理后台，MIT 协议，拿去改、拿去商用。

## 界面一览

| 首页 | 文章详情 |
|------|------|
| <img src="docs/screenshots/home.png" width="380" alt="首页截图，待补充"> | <img src="docs/screenshots/article.png" width="380" alt="文章详情截图，待补充"> |

| 管理后台 | 登录页（社交登录） |
|------|------|
| <img src="docs/screenshots/admin.png" width="380" alt="后台截图，待补充"> | <img src="docs/screenshots/login.png" width="380" alt="登录页截图，待补充"> |

> 截图待补：把图片放进 `docs/screenshots/`（命名见其中 README），表格自动生效。

## 特性

- **内容管理**：文章（CKEditor 富文本 / 草稿 / 置顶 / 精选 / 点赞 / 收藏）、分类、标签、独立页面
- **全文搜索**：中英文混合检索（自研 n-gram 分析器，中文无需分词器），搜索结果关键词高亮
- **互动**：嵌套评论 + 三态审核、评论回复**邮件通知**、站内通知、留言板
- **社交登录**：GitHub / Google / 微博 / 微信（django-allauth，配 key 即启用，零代码）
- **SEO**：RSS、sitemap、robots、发布后 IndexNow 推送（Bing/Google/Yandex 加速收录）
- **暗色模式**：跟随系统 / 手动切换 / 持久化
- **插件系统**：新增插件零配置（`plugins/` 放个目录即自动注册），内置阅读时间、IndexNow 两个示例
- **运营数据**：访问量统计、搜索词 Top10、后台统计面板（`/admin` + 自定义 Vue 后台）
- **工程化**：JWT 认证 + 限流、37 个测试用例、GitHub Actions CI、Docker Compose 一键部署

## 快速开始

### 方式一：Docker 一键部署（推荐）

```bash
git clone https://github.com/Tzhiqing-AI/my-blog.git && cd my-blog
docker compose up -d --build
```

打开 <http://localhost:8080>，后台入口 <http://localhost:8080/admin>。

- 默认账号 **`admin` / `admin123456`**（首次启动自动创建）——**上线后请立即改密码**
- 数据（数据库/上传文件/搜索索引）全部在 `data` 卷里，删容器不丢数据
- 可选：`cp .env.example .env` 后按需填 `SITE_NAME`、`OAUTH_*`、`EMAIL_*` 等，再 `docker compose up -d` 生效

### 方式二：开发模式

```bash
# 后端（Python 3.12，建议虚拟环境）
cd backend
pip install -r requirements.txt
# 生成 SECRET_KEY（也可不填，未配置时会自动生成临时 key 并告警）
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
# 编辑 .env（模板见仓库根 .env.example）
python manage.py migrate
python manage.py bootstrap   # 首次：自动创建 admin/admin123456
python manage.py runserver 0.0.0.0:8000

# 前端（Node 20+）
cd frontend
npm install
npm run dev   # http://localhost:5173（已代理 /api 到 8000）
```

## 站点个性化

| 改什么 | 怎么做 |
|--------|--------|
| 站点名（前端） | `frontend/.env.local` 加一行 `VITE_SITE_NAME=我的博客`（SPA 顶部/底部/默认标题） |
| 站点名（服务端渲染页/RSS） | 环境变量 `SITE_NAME`（默认 `My Blog`） |
| 主题色 | `frontend/src/App.vue` 顶部的 `--brand-*` 变量 |
| 默认账号密码 | `backend/users/management/commands/bootstrap.py` |

## 可选功能（默认全关，配环境变量即启用）

| 功能 | 变量 | 说明 |
|------|------|------|
| 社交登录 | `OAUTH_<GITHUB\|GOOGLE\|WEIBO\|WEIXIN>_CLIENT_ID/SECRET` | 配了哪个，登录页就出哪个按钮 |
| 评论邮件通知 | `EMAIL_HOST` `EMAIL_HOST_USER` `EMAIL_HOST_PASSWORD` `EMAIL_FROM` | 不配则邮件打印到控制台（开发期） |
| 搜索引擎收录推送 | `INDEXNOW_KEY` `SITE_URL` | 需站点根放 `{INDEXNOW_KEY}.txt` 验证文件 |
| Sentry 监控 | `SENTRY_DSN` | 前后端共用同一 DSN 前缀约定 |

社交登录注意：GitHub/Google 的 OAuth 应用回调地址要填 `https://你的域名/oauth/<provider>/login/callback/`。

## 插件开发

`backend/plugins/` 下新建一个含 `apps.py` 的目录即自动注册为 Django app，三个挂载点（信号 / 文章 API 输出扩展 / 模板上下文）：

```python
# plugins/reading_time/__init__.py（示例全文 20 行）
from plugins import register_article_hook

def _hook(data, article, context=None):
    data['reading_time'] = compute_reading_time(article.content)

register_article_hook(_hook)
```

详见 [`backend/plugins/README.md`](backend/plugins/README.md)。

## 技术栈

- **后端**：Django 6 + DRF + SimpleJWT + django-allauth + Haystack/Whoosh（中文 n-gram 分析）+ django-ckeditor + SQLite（默认，可切 MySQL）
- **前端**：Vue 3 + Vite + Pinia + Element Plus（暗色模式）+ CKEditor 5 + DOMPurify
- **工程**：GitHub Actions CI、Docker Compose、MIT License

## 目录结构

```
├── backend/              # Django 后端（api/blog/comments/... 10 个 app + plugins/ 插件目录）
├── frontend/             # Vue 3 SPA
├── docker/               # Dockerfile × 2 + nginx.conf + 启动脚本
├── docker-compose.yml    # 一键部署
├── .env.example          # 所有可选环境变量模板
└── .github/workflows/    # CI
```

## 参与贡献

欢迎 Issue 和 PR。开发前请先跑通后端测试（`cd backend && python manage.py test`）与前端检查（`cd frontend && npm run lint && npm run test && npm run build`）。

## 许可证

[MIT](LICENSE) — 随意使用，商用亦可，保留版权声明即可。

---

如果这个项目帮到了你，欢迎点个 ⭐ Star，这是它继续维护下去的最大动力。
