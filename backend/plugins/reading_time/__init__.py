"""阅读时间插件：给 /api/articles 输出追加 reading_time（分钟，中文按 400 字/分钟、英文 200 词/分钟估算）。"""
import re

from plugins import register_article_hook

# 粗算阅读时间：去掉 markdown/HTML 标记后，中文按 400 字/分钟、英文按 200 词/分钟
_HTML_RE = re.compile(r'<[^>]+>')
_MARKDOWN_RE = re.compile(r'[`*#>|_\[\]()!-]')


def compute_reading_time(content):
    text = _HTML_RE.sub('', content or '')
    text = _MARKDOWN_RE.sub('', text)
    cjk = len(re.findall(r'[\u4e00-\u9fff]', text))
    words = len(re.findall(r'[A-Za-z0-9]+', text))
    minutes = cjk / 400 + words / 200
    return max(1, round(minutes))


def _article_hook(data, article, context=None):
    data['reading_time'] = compute_reading_time(article.content)


register_article_hook(_article_hook)
