from django.db import models
from django.utils import timezone

class Visit(models.Model):
    ip_address = models.GenericIPAddressField(verbose_name='IP地址')
    user_agent = models.CharField(max_length=255, verbose_name='用户代理')
    path = models.CharField(max_length=255, verbose_name='访问路径')
    referer = models.CharField(max_length=255, blank=True, null=True, verbose_name='来源地址')
    created_at = models.DateTimeField(default=timezone.now, verbose_name='访问时间')

    class Meta:
        verbose_name = '访问记录'
        verbose_name_plural = '访问记录'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['path']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f'{self.ip_address} - {self.path} - {self.created_at}'


class SearchLog(models.Model):
    query = models.CharField(max_length=255, verbose_name='搜索词')
    result_count = models.IntegerField(default=0, verbose_name='结果数量')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='搜索时间')

    class Meta:
        verbose_name = '搜索日志'
        verbose_name_plural = '搜索日志'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.query} - {self.created_at}'

