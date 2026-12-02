"""评论邮件通知：你的评论收到回复（且回复已通过）时，邮件提醒原评论者。

best-effort 设计：任何异常只记 warning，绝不影响评论保存/审核流程。
未配置 EMAIL_HOST 时走 console 后端（开发环境邮件打印到日志）。
"""
import logging
import os

from django.conf import settings
from django.core.mail import send_mail

logger = logging.getLogger(__name__)


def notify_comment_email(comment):
    parent = comment.parent if comment.parent_id else None
    if comment.status != 'approved' or not parent:
        return
    recipient = (parent.author.email or '').strip()
    sender_email = (comment.author.email or '').strip()
    if not recipient or recipient == sender_email:
        return  # 没留邮箱，或自己回复自己
    site_url = os.getenv('SITE_URL', 'http://localhost')
    subject = f'你的评论收到新回复：{comment.article.title}'
    body = (
        f'你好 {parent.author.username}，\n\n'
        f'{comment.author.username} 在文章《{comment.article.title}》下回复了你的评论：\n\n'
        f'    {comment.content[:200]}\n\n'
        f'查看回复：{site_url}/article/{comment.article.slug}/\n'
    )
    try:
        send_mail(
            subject, body,
            settings.DEFAULT_FROM_EMAIL,
            [recipient],
            fail_silently=True,
        )
        logger.info('评论回复邮件已发送: %s -> %s', sender_email or '(无邮箱)', recipient)
    except Exception as e:
        logger.warning('评论回复邮件发送失败: %s', e)
