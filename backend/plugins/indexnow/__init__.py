"""IndexNow 插件：文章发布/更新后向搜索引擎（Bing/Google/Yandex 等）推送 URL，加速收录。

环境变量：
- INDEXNOW_KEY：站点验证密钥（需在站点根放 {key}.txt 文件），未配置则整个插件静默跳过
- INDEXNOW_ENDPOINT：推送地址，默认 https://api.indexnow.org/indexnow（Bing）
- SITE_URL：站点外网地址，默认 http://localhost

推送失败只记 warning，绝不影响文章保存。
"""
import os
import logging

import requests

logger = logging.getLogger(__name__)

ENDPOINT = os.getenv('INDEXNOW_ENDPOINT', 'https://api.indexnow.org/indexnow')
SITE_URL = os.getenv('SITE_URL', 'http://localhost').rstrip('/')
KEY = os.getenv('INDEXNOW_KEY', '')


def push_indexnow(urls):
    """向 IndexNow 端点推送 URL 列表，返回是否成功。"""
    if not KEY:
        return False
    payload = {
        'host': SITE_URL,
        'key': KEY,
        'keyLocation': f'{SITE_URL}/{KEY}.txt',
        'urlList': list(urls),
    }
    try:
        resp = requests.post(ENDPOINT, json=payload, timeout=10)
        if resp.status_code == 200:
            logger.info('IndexNow 推送成功: %s', payload['urlList'])
            return True
        logger.warning('IndexNow 推送失败: HTTP %s %s', resp.status_code, resp.text[:200])
        return False
    except requests.RequestException as e:
        logger.warning('IndexNow 推送异常: %s', e)
        return False


def on_article_saved(sender, instance, **kwargs):
    if instance.status != 'published':
        return
    push_indexnow([f'{SITE_URL}/article/{instance.slug}/'])
