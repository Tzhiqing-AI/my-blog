# 插件系统

参考 DjangoBlog 的插件架构（"插件即 Django app，自动发现"），针对本项目 **API 优先 + Vue SPA** 的特点裁剪了挂载点。

## 目录结构

```
backend/plugins/
├── __init__.py              # 注册表：两个挂载点（文章序列化钩子 / SSR 模板上下文）
├── context_processors.py    # 把上下文钩子桥接到 Django 模板（仅 legacy SSR 页面）
├── reading_time/            # 插件 1：阅读时间（序列化钩子示例）
└── indexnow/                # 插件 2：发布后推送搜索引擎（信号钩子示例）
```

`settings.py` 在启动时扫描 `plugins/` 目录，把**每个含 `apps.py` 的子目录**注册为 Django app。
**新增插件 = 新建目录 + 放文件，改 settings 一行都不用动。**

## 三个挂载点

### 1. 信号（推荐，零核心改动）

在自己的 `apps.py` 的 `ready()` 里连接 Django 信号（indexnow 插件即此模式）：

```python
def ready(self):
    from django.db.models.signals import post_save
    from blog.models import Article
    from plugins.myplugin import on_article_saved
    post_save.connect(on_article_saved, sender=Article)
```

### 2. 文章 API 输出扩展

核心在 `ArticleListSerializer`/`ArticleDetailSerializer.to_representation` 末尾调用了
`plugins.apply_article_hooks(data, article, context)`。插件只需注册一个钩子：

```python
# plugins/myplugin/__init__.py
from plugins import register_article_hook

def _hook(data, article, context=None):
    data['my_field'] = '...'

register_article_hook(_hook)
```

效果：`/api/articles` 列表和详情的每条输出自动多出 `my_field`。

### 3. SSR 模板上下文（可选）

```python
from plugins import register_context_fn
register_context_fn(lambda request: {'MY_FLAG': True})
```

结果会合并进所有服务端渲染页面的模板上下文。SPA 用户可忽略。

## 插件模板

```
plugins/myplugin/
├── __init__.py    # 逻辑 + 钩子注册
└── apps.py
    from django.apps import AppConfig
    class MyPluginConfig(AppConfig):
        name = 'plugins.myplugin'
        default = True
        def ready(self):
            ...连接信号...
```

## 注意事项

- 钩子函数要保持轻量（在 API 请求路径上同步执行），重活丢信号异步或单独端点。
- 插件出错不应拖垮核心：钩子内自行 try/except。
- 插件目录名就是 app label，避免与已有 app（blog/users/comments...）重名。
