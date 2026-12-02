from django.core.management.base import BaseCommand
from django.conf import settings


class Command(BaseCommand):
    help = '生成 robots.txt'

    def handle(self, *args, **options):
        site_url = getattr(settings, 'SITE_URL', 'http://localhost')

        content = f"""User-agent: *
Allow: /
Disallow: /admin/
Disallow: /api/
Disallow: /static/
Disallow: /media/

Sitemap: {site_url}/sitemap.xml
"""

        with open(settings.BASE_DIR / 'robots.txt', 'w', encoding='utf-8') as f:
            f.write(content)

        self.stdout.write(self.style.SUCCESS('robots.txt 生成成功'))
