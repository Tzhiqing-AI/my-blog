from django.db import models
from django.contrib.auth import get_user_model
from blog.models import Article

User = get_user_model()

class Comment(models.Model):
    STATUS_CHOICES = (
        ('pending', '待审核'),
        ('approved', '已通过'),
        ('rejected', '已拒绝'),
    )

    content = models.TextField(verbose_name='评论内容')
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='comments', verbose_name='文章')
    author = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='作者')
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='replies', verbose_name='父评论')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending', verbose_name='状态')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '评论'
        verbose_name_plural = '评论'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['article', 'status']),
            models.Index(fields=['author']),
        ]

    def __str__(self):
        return f'{self.author.username}: {self.content[:50]}'

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)
        if is_new and self.parent and self.parent.author != self.author:
            Notification.objects.create(
                user=self.parent.author,
                notification_type='reply',
                content=f'{self.author.username} 回复了你的评论',
                related_article=self.article,
                related_comment=self
            )
            # 新建即通过（如后台直接创建）且是回复他人评论时，邮件提醒原评论者
            if self.status == 'approved':
                from .notify import notify_comment_email
                notify_comment_email(self)

    def delete(self, *args, **kwargs):
        if self.parent and self.parent.author != self.author:
            Notification.objects.filter(related_comment=self).delete()
        super().delete(*args, **kwargs)


class Notification(models.Model):
    TYPE_CHOICES = (
        ('reply', '回复'),
        ('mention', '提及'),
        ('system', '系统'),
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications', verbose_name='用户')
    notification_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='system', verbose_name='类型')
    content = models.CharField(max_length=200, verbose_name='内容')
    is_read = models.BooleanField(default=False, verbose_name='已读')
    related_article = models.ForeignKey(Article, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='相关文章')
    related_comment = models.ForeignKey(Comment, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='相关评论')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        verbose_name = '通知'
        verbose_name_plural = '通知'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'is_read']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f'{self.user.username}: {self.content}'
