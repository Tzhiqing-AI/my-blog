"""bootstrap：全新数据库首次启动时自动创建 admin 账号，让使用者无需记 createsuperuser。

幂等：用户表非空时什么都不做。
默认账号 admin / admin123456 —— 请使用者部署后第一件事改密码。
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model


class Command(BaseCommand):
    help = '全新数据库时自动创建 admin/admin123456 超管账号（用户表非空则跳过）'

    def handle(self, *args, **options):
        User = get_user_model()
        if User.objects.exists():
            self.stdout.write(self.style.WARNING('用户表非空，跳过 bootstrap。'))
            return

        user = User.objects.create_superuser('admin', 'admin@example.com', 'admin123456')
        self.stdout.write(self.style.SUCCESS(
            f'已创建超管账号 {user.username}（密码 admin123456）—— 部署后请立即修改密码！'
        ))
