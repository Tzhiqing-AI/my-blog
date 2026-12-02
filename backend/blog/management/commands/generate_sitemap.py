from django.core.management.base import BaseCommand
from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from blog.models import Article
from django.urls import reverse as url_reverse


class BlogSitemap(Sitemap):
    changefreq = 'weekly'
    priority = 0.7

    def items(self):
        return Article.objects.filter(status='published', is_pinned=True)

    def lastmod(self, obj):
        return obj.updated_at


class ArticleSitemap(Sitemap):
    changefreq = 'monthly'
    priority = 0.6

    def items(self):
        return Article.objects.filter(status='published', is_pinned=False)

    def lastmod(self, obj):
        return obj.updated_at


class StaticSitemap(Sitemap):
    changefreq = 'monthly'
    priority = 0.5

    def items(self):
        return ['index', 'guestbook']

    def location(self, item):
        return url_reverse(item)


class Command(BaseCommand):
    help = '生成 sitemap.xml'

    def handle(self, *args, **options):
        from django.contrib.sitemaps import Sitemap
        from django.urls import get_resolver

        sitemaps = {
            'pinned': BlogSitemap,
            'articles': ArticleSitemap,
            'static': StaticSitemap,
        }

        from django.conf import settings
        from django.utils import timezone

        output = []
        output.append('<?xml version="1.0" encoding="UTF-8"?>')
        output.append('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">')

        site_url = getattr(settings, 'SITE_URL', 'http://localhost')

        for sitemap in sitemaps.values():
            for item in sitemap().items():
                loc = f'{site_url}{item.get_absolute_url() if hasattr(item, "get_absolute_url") else url_reverse(item) if isinstance(item, str) else f"/article/{item.slug}"}'
                lastmod = sitemap().lastmod(item) if hasattr(sitemap(), 'lastmod') else None
                changefreq = sitemap().changefreq
                priority = sitemap().priority

                output.append('  <url>')
                output.append(f'    <loc>{loc}</loc>')
                if lastmod:
                    output.append(f'    <lastmod>{timezone.localtime(lastmod).strftime("%Y-%m-%d")}</lastmod>')
                output.append(f'    <changefreq>{changefreq}</changefreq>')
                output.append(f'    <priority>{priority}</priority>')
                output.append('  </url>')

        output.append('</urlset>')

        with open(settings.BASE_DIR / 'sitemap.xml', 'w', encoding='utf-8') as f:
            f.write('\n'.join(output))

        self.stdout.write(self.style.SUCCESS('sitemap.xml 生成成功'))
