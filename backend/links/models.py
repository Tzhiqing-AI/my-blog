from django.db import models

class Link(models.Model):
    name = models.CharField(max_length=50, verbose_name='网站名称')
    url = models.URLField(verbose_name='网站URL')
    description = models.TextField(max_length=200, blank=True, null=True, verbose_name='网站描述')
    order = models.IntegerField(default=0, verbose_name='排序')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    
    class Meta:
        verbose_name = '友情链接'
        verbose_name_plural = '友情链接'
        ordering = ['order', '-created_at']
    
    def __str__(self):
        return self.name

