# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 开发环境

后端统一使用 conda 环境 **py312**（Python 3.12.16，位于 `D:\miniconda3\envs\py312`）启动。原先的 `backend/venv/` 已删除：它的基座 Python（`C:\Users\lenovo\AppData\Local\Programs\Python\Python312`）早已不存在，`Scripts/python.exe` 一调用就报 `No Python at ...`；目录本身 104 MB，不是 git 仓库，除本文件外全项目无任何代码/配置引用它。

```bash
# 激活环境（git bash 下先 source conda 钩子）
source D:/miniconda3/etc/profile.d/conda.sh
conda activate py312

# 或不激活，直接用绝对路径解释器
D:/miniconda3/envs/py312/python.exe manage.py runserver
```

后端依赖统一在 `backend/requirements.txt`（钉版）。py312 中已安装的后端依赖：Django 6.0.4、djangorestframework 3.16.1、djangorestframework-simplejwt、django-filter、django-cors-headers、django-ckeditor、django-haystack + whoosh、django-allauth 65.23（社交登录）、Markdown、bleach、Pillow、python-dotenv、sentry-sdk、django-redis/redis、mysqlclient、gunicorn。若新建环境：`pip install -r backend/requirements.txt`。

## 开发命令

### 后端 (Django)

```bash
cd backend
conda activate py312   # 或改用 D:/miniconda3/envs/py312/python.exe
```

- **运行开发服务器**: `python manage.py runserver`（端口 8000）
- **检查项目**: `python manage.py check`
- **数据库迁移**:
  - 生成迁移文件: `python manage.py makemigrations`
  - 应用迁移: `python manage.py migrate`
- **运行测试**: `python manage.py test`（当前 37 个用例，全部通过；必须在 `backend/` 目录下运行，在仓库根运行会因 `sys.path` 不同而找到 0 个用例）
- **首次启动**: `python manage.py bootstrap`（用户表为空时自动创建 `admin/admin123456` 超管，幂等；Docker 入口脚本已内置）
- **搜索索引**: `python manage.py rebuild_index`（增量由 `RealtimeSignalProcessor` 自动处理，一般无需手动重建）
- **SEO 生成**:
  - `python manage.py generate_robots` → 写入 `BASE_DIR/robots.txt`
  - `python manage.py generate_sitemap` → 写入 `BASE_DIR/sitemap.xml`
  - `SITE_URL` 未在 settings 中定义，默认回退 `http://localhost`
- **用户脚本**（均硬编码用户名 `admin`、密码 `123456`，不接受命令行参数）:
  - 设置密码: `python set_password.py`
  - 重置管理员密码（不存在则创建）: `python reset_admin_password.py`
  - 重置超级用户密码: `python reset_superuser_password.py`
  - 列出所有用户及 staff/superuser 状态: `python check_superuser.py`
  - 冒烟验证 settings 可导入: `python test_django.py`

注意：脚本用 `django.setup()` 直接读 `backend/.env`，操作的是真实数据库，不是测试库。

### 前端 (Vue 3 + Vite)

```bash
cd frontend
```

- **启动开发服务器**: `npm run dev`（端口 5173，代理 `/api`、`/admin`、`/media` 到 http://127.0.0.1:8000）
- **构建生产版本**: `npm run build`（输出 `frontend/dist/`）
- **预览构建内容**: `npm run preview`
- **单元测试**: `npm run test`（vitest，jsdom 环境）/  watch: `npm run test:watch`
- **格式化**: `npm run format`（prettier 写回 `src/`）
- **静态检查**: `npm run lint` / 自动修复 `npm run lint:fix`
  - `eslint.config.js` 已为 `.vue` 单独配置 `vue-eslint-parser`（旧版 flat config 缺这条，会对所有 `.vue` 报 `Parsing error: Unexpected token <`）。当前 `npm run lint` 结果是 0 errors + 18 个 `no-console` warning。

后端和前端需要同时运行：Django 提供 `/api/*`，Vue dev server 通过代理访问。

### Docker 一键部署

```bash
docker compose up -d --build   # 前端 http://localhost:8080，后台 /admin，默认账号 admin/admin123456
```
镜像定义在 `docker/`（backend 为 gunicorn + 启动脚本，frontend 为 node 构建 + nginx 反代 /api），数据全在 `data` 卷；CI 见 `.github/workflows/ci.yml`。

## 项目结构

`myblog/settings.py` 中 `BASE_DIR = Path(__file__).resolve().parent.parent.parent`，即**仓库根目录**（不是 `backend/`）。因此数据库、索引、media、静态目录都指向仓库根（`static/`、`media/` 目前还不存在：`media/` 首次上传时才创建，`static/` 缺失即 `staticfiles.W004` 警告）：

```
.
├── backend/              # Django 后端（manage.py 所在）
│   ├── myblog/           # 项目配置: settings.py / urls.py / wsgi.py / asgi.py / haystack_analyzer.py
│   ├── api/              # 统一 API（ serializers, views, urls）
│   ├── blog/             # Article / Category / Tag / Favorite + HTML 视图 + 模板 + management commands
│   ├── users/            # 自定义 User 模型 + Django 登录注册视图 + 模板
│   ├── comments/         # Comment + Notification 模型 + notify.py（评论邮件通知）+ 搜索索引 + HTML 视图
│   ├── guestbook/        # Message 模型 + HTML 视图 + 模板
│   ├── links/            # Link 模型
│   ├── analytics/        # Visit / SearchLog 模型 + AnalyticsMiddleware
│   ├── plugins/          # 插件系统：reading_time / indexnow，自动发现，开发指南见 plugins/README.md
│   ├── static/ media/    # 空的历史残留目录，Django 实际用的是仓库根的 static/ media/
│   ├── .env              # 环境变量（SECRET_KEY 可选，缺失时自动生成临时 key 并告警）
│   ├── test_django.py check_superuser.py set_password.py
│   ├── reset_admin_password.py reset_superuser_password.py
│   └── manage.py
├── frontend/             # Vue 3 SPA（Vite + vitest + eslint + prettier）
│   ├── src/
│   ├── dist/             # 构建产物
│   ├── .env.local        # VITE_SENTRY_DSN / VITE_APP_ENV / VITE_API_BASE_URL
│   ├── vite.config.js vitest.config.js eslint.config.js .prettierrc
│   └── package.json
├── db.sqlite3            # 实际使用的数据库（backend/db.sqlite3 是旧副本）
├── whoosh_index/         # Haystack/Whoosh 搜索索引
├── robots.txt sitemap.xml  # 由 management command 生成
├── .env.example          # 环境变量模板
└── .gitignore
```

## 项目架构

前后端分离的全栈应用。后端同时暴露两种界面：**Django 服务端渲染页面**（`blog/templates`、`users/templates`、`guestbook/templates`，含 RSS `feed/`）和 **REST API**；前端是消费同一套 API 的 Vue SPA。日常开发以前端 SPA + `/api` 为主，Django 模板属于并存的旧渲染路径。

### 后端架构 (Django)

- **`backend/myblog/`**: 项目配置。SQLite（仓库根 `db.sqlite3`），时区 `Asia/Shanghai`，语言 `zh-hans`，`SITE_ID = 1`（启用 `django.contrib.sites`），`AUTH_USER_MODEL = 'users.User'`。
- **`backend/api/`**: 统一 API 入口，`DefaultRouter` 注册 articles/categories/tags/comments/messages/links/notifications，外加函数式端点（auth、upload、stats、draft、search）。URL 前缀 `/api/`。
- **`backend/blog/`**: `Article`（`RichTextField` CKEditor，status `draft|published`，view_count/like_count/is_featured/is_pinned，通过 `Favorite` 中间模型和 `liked_by` 记录用户行为）、`Category`、`Tag`、`Favorite`、`Page`（独立页面，不进分类/标签/搜索，slug 留空自动回退 `page-{pk}`，读写复用 Article 的 `render_content_html` markdown+bleach 管线）。`Article.content_html` 按 `article_content_{id}_{updated_at}` 缓存。`ArticleIndex` 供 Haystack 检索，只索引已发布文章。
- **`backend/plugins/`**: 插件系统（参考 DjangoBlog 架构，针对 API 优先裁剪）。`settings.py` 启动时扫描 `plugins/` 下含 `apps.py` 的子目录自动注册为 app，新增插件零配置。三个挂载点：① 信号（插件在 `AppConfig.ready()` 里 connect，如 indexnow 监听 Article post_save）；② 序列化器扩展钩子（`plugins.register_article_hook`，Article 列表/详情 `to_representation` 末尾统一调用，如 reading_time 追加 `reading_time` 字段）；③ SSR 模板上下文（`plugins.context_processors.plugin_context`）。开发指南在 `plugins/README.md`。
- **`backend/users/`**: 自定义 `User(AbstractUser)` + `avatar`、`bio`。
- **`backend/comments/`**: `Comment`（自引用 `parent` 实现嵌套回复，status `pending|approved|rejected`），以及 **`Notification` 模型也在此 app 中** —— 别人回复你的评论时自动创建 `reply` 通知；`notify.py` 提供邮件通知（回复通过时给原评论者发信，best-effort，未配 `EMAIL_HOST` 时邮件打到控制台日志）。`CommentIndex` 只索引已通过评论。
- **`backend/guestbook/`**: 留言板 `Message`（同样三态审核）。
- **`backend/links/`**: 友情链接 `Link`（按 `order` 排序）。
- **`backend/analytics/`**: `AnalyticsMiddleware` 记录非 `/admin/ /static/ /media/` 请求到 `Visit`；`SearchLog` 由 `api.views.SearchView` 写入。两者通过 `/api/stats/` 汇总。

#### 技术栈细节

- **认证**: JWT（rest_framework_simplejwt），Access 1 小时、Refresh 7 天，`ROTATE_REFRESH_TOKENS=True` + `BLACKLIST_AFTER_ROTATION=True`，`SIGNING_KEY` 取 `JWT_SIGNING_KEY`；未设置时用 `sha256(SECRET_KEY)` 派生 64 字节密钥（PyJWT 要求 HMAC 密钥 ≥32 字节，直接回退短 SECRET_KEY 会触发 `InsecureKeyLengthWarning`）。登出通过 refresh token 黑名单。
- **社交登录**: django-allauth 65.x（MIDDLEWARE 必须含 `allauth.account.middleware.AccountMiddleware`，缺了启动报 `ImproperlyConfigured`）。`/oauth/` 下挂 `allauth.urls`：发起 `/oauth/<provider>/login/`，回调 `/oauth/<provider>/login/callback/`（注意不是 `/callback/`）。provider 是否启用完全由 `.env` 的 `OAUTH_*_CLIENT_ID/SECRET` 决定（github/google/weibo/weixin 四个 app 始终在 INSTALLED_APPS，没配 key 的 provider 登录页不显示按钮）。OAuth 成功后 allauth 设 session，`/api/auth/oauth-exchange/` 把 session 用户兑成 JWT，302 回 `OAUTH_RETURN_URL`（默认 `/login`）并把 token 放 URL fragment，SPA 登录页从 `location.hash` 取 token。首次社交登录自动建号（`SOCIALACCOUNT_AUTO_SIGNUP=True`）。
- **权限**: 默认 `IsAuthenticatedOrReadOnly`；视图集用 `AdminWritePermissionMixin`（写需 `IsAdminUser`，如 categories/tags/links）、`WritePermissionMixin`（写需登录，如 comments/messages）、`IsOwnerOrReadOnly`（文章更新/删除需作者本人或 admin）。`NotificationViewSet` 只读且必须登录。
- **限流**: `AnonRateThrottle` + `ScopedRateThrottle`，`anon 100/hour`、`auth 20/min`、`message 10/min`、`comment 10/min`、`article 30/min`。
- **分页**: `PageNumberPagination`，每页 10 条。
- **过滤**: `DjangoFilterBackend`（`status`）+ `SearchFilter`（title/content/summary）+ `OrderingFilter`（created_at/view_count）。
- **id/slug 双兼容**: Article/Category/Tag 的 `get_object()` 对非数字 lookup 按 `slug` 查找，数字按 `pk`；`?category=` / `?tag=` 同样同时支持 id 和 slug。前台用 slug，后台用 id。
- **搜索**: Haystack + WhooshEngine，索引路径 `BASE_DIR/whoosh_index`（仓库根），`HAYSTACK_SIGNAL_PROCESSOR = RealtimeSignalProcessor`。`myblog/haystack_analyzer.py` 提供中英文混合分析器（英文按词、汉字拆 unigram + bigram），被 `ArticleIndex`/`CommentIndex` 使用。`/api/search/` 额外返回 `highlighted_title`/`highlighted_summary`（`api/highlight.py`：英文按词边界、中文按子串包 `<mark>`，前端用 DOMPurify 后 v-html 渲染）。
- **邮件**: `EMAIL_HOST` 未配时回退 console 后端（邮件打印到日志不报错）；评论回复通过时由 `comments/notify.py` 发邮件提醒原评论者（只发一次，重复审核不重发）。
- **草稿**: `/api/draft/` 用 Django cache（默认 LocMemCache，未配置 `CACHES`）按 `draft_{user_id}` 存 24h，不是数据库字段。
- **富文本**: django-ckeditor（CKEditor 4，启动时会有 `ckeditor.W001` 警告）；前端编辑页用 `@ckeditor/ckeditor5-vue`。
- **CORS**: 由 `CORS_ALLOWED_ORIGINS` 环境变量解析，`CORS_ALLOW_CREDENTIALS=True`。
- **Sentry**: 后端 `SENTRY_DSN` 为空则跳过初始化并打 warning；前端仅在 `VITE_SENTRY_DSN` 非 placeholder 时初始化。
- **静态/媒体**: `STATIC_URL=static/`、`STATICFILES_DIRS=[BASE_DIR/'static']`（仓库根，目前不存在 → `staticfiles.W004` 警告）；`MEDIA_URL=media/`、`MEDIA_ROOT=BASE_DIR/'media'`，仅 `DEBUG=True` 时由 Django 直接伺服。

#### API 端点速查

| 端点 | 方法 | 说明 |
|------|------|------|
| `/api/articles` | GET/POST | 文章列表（游客只见 `published`，staff 可见草稿）/创建 |
| `/api/articles/{id或slug}` | GET/PUT/DELETE | 详情（GET 会原子递增 view_count）/更新/删除（需作者或 admin） |
| `/api/articles/featured/` | GET | 按 view_count 取 Top5 |
| `/api/articles/{id}/comments/` | GET | 该文章已通过的顶层评论（含 replies） |
| `/api/articles/{id}/favorite/` | POST | 收藏/取消收藏（切换，需登录） |
| `/api/articles/{id}/like/` | POST | 点赞/取消点赞（切换，需登录） |
| `/api/categories` | GET/POST | 列表（含 published 文章计数）/创建（写需 admin） |
| `/api/categories/{id或slug}` | GET/PUT/DELETE | 同上 |
| `/api/tags` | GET/POST | 标签列表/创建 |
| `/api/tags/{id或slug}` | GET/PUT/DELETE | 同上 |
| `/api/comments` | GET/POST | 列表（非 staff 只见 approved 顶层）/创建（需登录） |
| `/api/comments/{id}/approve/` `reject/` | POST | 审核评论 |
| `/api/messages` | GET/POST | 留言列表（非 staff 只见 approved）/创建（需登录） |
| `/api/messages/{id}/approve/` `reject/` | POST | 审核留言 |
| `/api/links` | GET/POST | 友情链接（写需 admin） |
| `/api/notifications` | GET | 当前用户通知（只读） |
| `/api/notifications/{id}/mark_read/` | POST | 单条标记已读 |
| `/api/notifications/mark_all_read/` | POST | 全部标记已读 |
| `/api/notifications/unread_count/` | GET | 未读数量 |
| `/api/auth/register/` | POST | 注册（username/email/password/password_confirm） |
| `/api/auth/login/` | POST | 获取 access/refresh token |
| `/api/auth/refresh/` | POST | 刷新 token（会轮换） |
| `/api/auth/logout/` | POST | 黑名单 refresh token |
| `/api/auth/profile/` | GET/PUT | 当前用户资料 |
| `/api/auth/change-password/` | POST | 校验旧密码并改密 |
| `/api/auth/users/count/` | GET | 用户总数 |
| `/api/auth/username-check/?username=` | GET | 用户名是否可用 |
| `/api/auth/oauth/providers/` | GET | 当前启用的社交登录 provider 列表（前端登录页按钮） |
| `/api/auth/oauth-exchange/` | GET | allauth 回调后 session 兑 JWT，302 回 `OAUTH_RETURN_URL`（token 在 fragment） |
| `/api/pages` `/api/pages/{id或slug}` | GET/POST/PUT/DELETE | 独立页面（游客读，写需 admin；slug 留空自动回退 `page-{pk}`） |
| `/oauth/<provider>/login/` | GET | 发起社交登录（github/google/weibo/weixin，配了 key 的才可用） |
| `/oauth/<provider>/login/callback/` | GET | allauth 回调，成功 302 到 `/api/auth/oauth-exchange/` |
| `/api/stats/` | GET | 后台统计（需 admin）：文章/评论/留言/用户数、今日/周/月访问量、Top5 文章、Top10 搜索词 |
| `/api/upload/image/` | POST | 上传图片（admin，≤10MB）→ `{'url': '/media/images/...'}` |
| `/api/upload/avatar/` | POST | 上传头像（登录用户，≤5MB）并写入 `user.avatar` |
| `/api/draft/` | GET/POST/DELETE | 读写/清除当前用户草稿缓存 |
| `/api/search/?q=` | GET | Haystack 全文检索（最多 100 条命中，只返回 published），并写 SearchLog；结果带 `highlighted_title`/`highlighted_summary`（`<mark>` 高亮） |

#### Django 服务端渲染路由

| 路由 | 视图 | 说明 |
|------|------|------|
| `/` | `blog.views.index` | 文章列表页（每页 10，侧边栏：分类/标签/最新 5 篇/友情链接） |
| `/article/<slug>/` | `blog.views.article_detail` | 文章详情，view_count 原子递增 |
| `/category/<slug>/` `/tag/<slug>/` | `category_list` / `tag_list` | 分类、标签列表 |
| `/search/?q=` | `blog.views.search` | 模板内搜索（icontains，不走 Haystack） |
| `/feed/` | `ArticleFeed` | RSS（最新 10 篇，含 enclosure 封面）。Django 6 的 Feed 不再把 `request` 挂在实例上，`ArticleFeed.__call__` 自己存一份给 `item_enclosure_url()` 用 |
| `/comments/add/<article_id>/` | `comments.views.add_comment` | 表单式添加评论 |
| `/users/register/ login/ logout/` | `users.views` | 表单式注册/登录/登出 |
| `/guestbook/` | `guestbook.views.guestbook` | 留言板页面 |
| `/admin/` | Django admin | 后台管理 |

### 前端架构 (Vue 3)

响应式 SPA：

- **构建工具**: Vite（端口 5173），路径别名 `@` → `src/`
- **框架**: Vue 3（Composition API），`App.vue` + `views/` 全部懒加载
- **状态管理**: Pinia（`stores/auth.js` 认证与管理员判断、`stores/article.js`）
- **路由**: Vue Router（`createWebHistory`），全局守卫：`requiresAuth` 未登录跳转 Login 并带 `redirect`；`requiresAdmin` 非管理员提示并回首页
- **UI 组件库**: Element Plus（全量注册 `@element-plus/icons-vue`）
- **富文本编辑**: `@ckeditor/ckeditor5-vue` + `ckeditor5-build-classic`
- **网络请求**: Axios（`api/axios_instance.js` 封装，`baseURL` 硬编码 `/api`；请求拦截器统一注入 JWT 与全局 loading，401 走 refresh/登出）
- **内容渲染**: marked.js + highlight.js + DOMPurify
- **暗色模式**: `utils/theme.js`（`localStorage` 持久化，未手动选过则跟随系统 `prefers-color-scheme`），`main.js` 首帧前 `initTheme()` 防闪白屏；`html.dark` 时 Element Plus 走 `theme-chalk/dark/css-vars.css`，自定义变量（`--ink-*`/`--bg-*`/`--line`/`--shadow-*`）在 `App.vue` 里定义 `.dark` 覆盖。切换按钮在 `Header.vue`。
- **搜索高亮渲染**: `Search.vue` 用 `v-html` + DOMPurify 渲染后端返回的 `highlighted_title`/`highlighted_summary`（`<mark>` 标签，全局样式在 `App.vue`）。
- **社交登录**: `Login.vue` 从 `/auth/oauth/providers/` 拉取可用 provider 渲染按钮，点击整页跳到 `/oauth/<provider>/login/`；allauth 回调后经 `oauth-exchange` 带 JWT 回 `/login#access=...`，登录页 mount 时从 `location.hash` 取 token 完成登录。
- **图片压缩**: `utils/compress.js`（上传前压缩），`components/LazyImage.vue` 懒加载
- **侧边栏逻辑**: `utils/sidebar.js`（有对应 `sidebar.test.js`）
- **管理后台布局**: `components/AdminLayout.vue`
- **错误监控**: `@sentry/vue`，`main.js` 中仅在 `VITE_SENTRY_DSN` 非 placeholder 时 `Sentry.init`
- **代理**: `/api`、`/media` 代理到 127.0.0.1:8000；`/admin` 带 `bypass`——浏览器整页导航（`Accept: text/html`）回退 `index.html` 交给 Vue Router，XHR/fetch 仍代理到 Django

#### 前端文件结构

```
frontend/src/
  App.vue main.js
  views/
    Home.vue Article.vue Category.vue Tag.vue Search.vue Guestbook.vue
    Login.vue Register.vue Profile.vue
    admin/ Dashboard.vue ArticleManage.vue ArticleEdit.vue CommentManage.vue MessageManage.vue
  components/ Header.vue Footer.vue Layout.vue AdminLayout.vue LazyImage.vue
  api/ axios_instance.js
  stores/ auth.js article.js
  utils/ compress.js sidebar.js sidebar.test.js theme.js
  router/ index.js
```

路由映射：`/`、`/article/:slug`、`/category/:slug`、`/tag/:slug`、`/search`、`/guestbook`、`/login`、`/register`、`/profile`(auth)、`/admin`(admin)、`/admin/articles`、`/admin/articles/create`、`/admin/articles/:id/edit`、`/admin/comments`、`/admin/messages`。

## 当前状态与已知问题

- 后端 `manage.py check` 通过（2 个 warning：`ckeditor.W001`、`staticfiles.W004` 指向不存在的仓库根 `static/`）；`manage.py test` 37 个用例全部通过（含 16 个新功能测试 `api/tests_features.py`：插件/高亮/页面/OAuth/评论邮件）。
- `runserver` 日志里的 `UnorderedObjectListWarning`：`/api/articles/` 分页配了 OrderingFilter 但默认 queryset 顺序注解，无 `?ordering=` 时分页可能不稳定。
- 已修复：`/feed/` 的 `self.request`（现返回 200）、`npm run lint` 的 `.vue` 解析错误（现 0 errors）、JWT 回退密钥过短（现 `sha256` 派生）。
- `frontend/package.json` 显式声明了 `vue-eslint-parser`（原本只是 `eslint-plugin-vue` 的传递依赖）。

## 环境变量

- `backend/.env`：`DEBUG`、`SENTRY_DSN`（留空即禁用）、`CORS_ALLOWED_ORIGINS`、`DJANGO_ENV`；`SECRET_KEY` 可不填（缺失时 settings 自动生成临时随机 key 并打 warning，重启即变、已发 JWT 会失效，生产务必配置）；可选 `ALLOWED_HOSTS`、`JWT_SIGNING_KEY`、`SENTRY_TRACES_SAMPLE_RATE`。路径类环境变量（可 Docker 覆盖）：`DB_PATH`、`MEDIA_ROOT`、`STATIC_ROOT`、`STATIC_DIR`、`WHOOSH_INDEX_PATH`；站点名 `SITE_NAME`（SSR 模板/RSS 用，前端用 `VITE_SITE_NAME`）。模板见仓库根 `.env.example`。
- 社交/邮件/SEO 相关（均可留空，留空即该功能降级/禁用）：
  - `OAUTH_<PROVIDER>_CLIENT_ID/SECRET`（`GITHUB`/`GOOGLE`/`WEIBO`/`WEIXIN`）+ `OAUTH_RETURN_URL`：哪个 provider 配了 id/secret，登录页就出现哪个按钮。
  - `EMAIL_HOST`/`EMAIL_PORT`/`EMAIL_USE_TLS`/`EMAIL_HOST_USER`/`EMAIL_HOST_PASSWORD`/`EMAIL_FROM`：不配 `EMAIL_HOST` 时邮件走 console 后端（打印到日志）。
  - `SITE_URL`、`INDEXNOW_KEY`（+ 可选 `INDEXNOW_ENDPOINT`）：IndexNow 插件发布后推送搜索引擎；需站点根放 `{INDEXNOW_KEY}.txt` 验证文件。
- `frontend/.env.local`：`VITE_SENTRY_DSN`、`VITE_APP_ENV`（均在 `main.js` 使用）；`VITE_API_BASE_URL` 目前未被引用。

## 技术栈

- **后端**: Python 3.12 (conda env `py312`), Django 6.0.4, Django REST Framework, SimpleJWT, django-allauth（社交登录）, SQLite, Haystack + Whoosh（CJK ngram 分析器 + 搜索词高亮）, django-ckeditor, django-filter, django-cors-headers, django-redis, Markdown + bleach, Sentry, gunicorn
- **前端**: JavaScript, Vue 3, Vite, Pinia, Vue Router, Element Plus（含暗色模式）, CKEditor 5, Axios, marked.js, highlight.js, DOMPurify, Sentry, vitest, ESLint, Prettier
