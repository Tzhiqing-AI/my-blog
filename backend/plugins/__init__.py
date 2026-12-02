"""
插件系统（参考 DjangoBlog 的插件架构，针对本项目 API 优先的特点做了裁剪）。

插件 = `plugins/` 下任意包含 `apps.py` 的子目录，settings.py 自动发现并注册为 Django app。

核心不感知任何具体插件，只提供三个挂载点：

1. 信号（零侵入）：插件在自己的 AppConfig.ready() 里
   `django.db.models.signals.post_save.connect(...)`，如 indexnow 插件监听
   Article 发布后推送 IndexNow。

2. 序列化器扩展：`register_article_hook(fn)`
   fn(data, article, context) → 原地往 Article 列表/详情 API 输出里追加字段。
   核心只改了 ArticleListSerializer/ArticleDetailSerializer 的 to_representation。
   例：reading_time 插件给每篇文章追加 reading_time 字段。

3. 模板上下文：`register_context_fn(fn)`
   fn(request) -> dict，会被合并进所有 SSR 模板的上下文（plugins.context_processors）。
   仅影响 legacy 服务端渲染页面，不影响 Vue SPA。

新建插件：在 plugins/ 下建目录，放 `__init__.py` + `apps.py`（AppConfig，ready() 里
挂钩子），重启即生效。详见 plugins/README.md。
"""

_article_hooks = []
_context_fns = []


def register_article_hook(fn):
    """注册一个给 Article 序列化输出追加字段的钩子：fn(data: dict, article, context)。"""
    _article_hooks.append(fn)


def register_context_fn(fn):
    """注册一个 SSR 模板上下文生成器：fn(request) -> dict（可为 None）。"""
    _context_fns.append(fn)


def apply_article_hooks(data, article, context=None):
    for fn in _article_hooks:
        fn(data, article, context)
    return data


def plugin_context(request):
    ctx = {}
    for fn in _context_fns:
        result = fn(request)
        if result:
            ctx.update(result)
    return ctx
