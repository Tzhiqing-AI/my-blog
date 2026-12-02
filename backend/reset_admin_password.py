import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myblog.settings')
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

# 检查是否存在admin用户
try:
    admin = User.objects.get(username='admin')
    admin.set_password('123456')
    admin.is_staff = True
    admin.is_superuser = True
    admin.save()
    print('已重置admin用户密码为: 123456')
except User.DoesNotExist:
    # 创建新的admin用户
    admin = User.objects.create_superuser('admin', 'admin@example.com', '123456')
    print('已创建admin用户，密码为: 123456')
