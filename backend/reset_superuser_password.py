import os
import django

# 设置Django环境变量
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myblog.settings')
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

# 重置超级用户密码
user = User.objects.get(username='admin')
user.set_password('123456')
user.save()

print('超级用户密码已重置为: 123456')
print('用户名: admin')
