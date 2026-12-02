#!/bin/sh
# 首次启动：SECRET_KEY 持久化 + 迁移 + 建默认 admin + 收集静态文件，然后起 gunicorn
set -e
cd /app

# SECRET_KEY：外部未注入时，优先复用数据卷里上次生成的，保证容器重建后 JWT 不失效
if [ -z "$SECRET_KEY" ]; then
  if [ -f /data/.secret_key ]; then
    SECRET_KEY=$(cat /data/.secret_key)
  else
    SECRET_KEY=$(python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())")
    echo "$SECRET_KEY" > /data/.secret_key
    echo "[entrypoint] 已生成随机 SECRET_KEY 并持久化到 /data/.secret_key"
  fi
  export SECRET_KEY
fi

mkdir -p /data/media /data/static

python manage.py migrate --noinput
python manage.py bootstrap
python manage.py collectstatic --noinput --clear || echo "[entrypoint] collectstatic 跳过（无静态文件目录）"

exec gunicorn myblog.wsgi:application --bind 0.0.0.0:8000 --workers 2 --timeout 120
