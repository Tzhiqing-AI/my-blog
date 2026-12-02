import os
import django

# 设置Django环境变量
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myblog.settings')
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

# 检查所有用户
print("所有用户:")
for user in User.objects.all():
    print(f"用户名: {user.username}, 邮箱: {user.email}, 是staff: {user.is_staff}, 是superuser: {user.is_superuser}")
