from django.apps import AppConfig


class ReadingTimeConfig(AppConfig):
    name = 'plugins.reading_time'
    verbose_name = '阅读时间插件'
    default = True

    def ready(self):
        # 插件钩子在包导入时已注册（plugins/reading_time/__init__.py）
        pass
