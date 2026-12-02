import os
import django

# 设置Django环境变量
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myblog.settings')
django.setup()

print('Django imported successfully!')
print('Settings module:', django.conf.settings.SETTINGS_MODULE)
print('Database:', django.conf.settings.DATABASES['default']['ENGINE'])
