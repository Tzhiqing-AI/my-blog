import os
import django

# 设置Django环境变量
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myblog.settings')
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

if __name__ == '__main__':
    user = User.objects.get(username='admin')
    user.set_password('123456')
    user.save()
    print('Password set successfully')
