"""SSR 模板上下文：把各插件 register_context_fn 的结果 + 站点配置合并进模板 context。

在 settings.TEMPLATES 的 context_processors 里加一行：
    'plugins.context_processors.plugin_context',
不影响 Vue SPA（SPA 走 REST API，不经过模板渲染）。

注意：Django 6 没有内置的 settings 上下文处理器，站点级变量（SITE_NAME）在这里统一暴露。
"""
from django.conf import settings as django_settings

from plugins import plugin_context as _collect


def plugin_context(request):
    ctx = _collect(request)
    ctx['SITE_NAME'] = getattr(django_settings, 'SITE_NAME', 'My Blog')
    return ctx
