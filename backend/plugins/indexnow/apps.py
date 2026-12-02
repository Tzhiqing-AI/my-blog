from django.apps import AppConfig


class IndexNowConfig(AppConfig):
    name = 'plugins.indexnow'
    verbose_name = 'IndexNow 插件'
    default = True

    def ready(self):
        from django.db.models.signals import post_save
        from blog.models import Article
        from plugins.indexnow import on_article_saved
        post_save.connect(on_article_saved, sender=Article)
