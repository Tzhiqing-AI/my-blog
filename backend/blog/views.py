from django.shortcuts import render, get_object_or_404
from django.conf import settings
from django.core.paginator import Paginator
from django.contrib.syndication.views import Feed
from django.urls import reverse
from django.db.models import F
from .models import Article, Category, Tag
from links.models import Link


def get_sidebar_data():
    """DRY: 统一获取侧边栏数据"""
    return {
        'categories': Category.objects.all(),
        'tags': Tag.objects.all(),
        'latest_articles': Article.objects.filter(status='published').order_by('-created_at')[:5],
        'links': Link.objects.all(),
    }


def index(request):
    articles = Article.objects.filter(status='published').order_by('-created_at')
    paginator = Paginator(articles, 10)
    page = request.GET.get('page')
    page_obj = paginator.get_page(page)
    
    sidebar = get_sidebar_data()
    return render(request, 'blog/index.html', {
        'page_obj': page_obj,
        **sidebar
    })

def article_detail(request, slug):
    article = get_object_or_404(Article, slug=slug, status='published')
    # 原子递增阅读量
    Article.objects.filter(pk=article.pk).update(view_count=F('view_count') + 1)
    article.refresh_from_db()

    sidebar = get_sidebar_data()
    return render(request, 'blog/article_detail.html', {
        'article': article,
        **sidebar
    })

def category_list(request, slug):
    category = get_object_or_404(Category, slug=slug)
    articles = Article.objects.filter(category=category, status='published').order_by('-created_at')
    paginator = Paginator(articles, 10)
    page = request.GET.get('page')
    page_obj = paginator.get_page(page)

    sidebar = get_sidebar_data()
    return render(request, 'blog/category_list.html', {
        'category': category,
        'page_obj': page_obj,
        **sidebar
    })

def tag_list(request, slug):
    tag = get_object_or_404(Tag, slug=slug)
    articles = Article.objects.filter(tags=tag, status='published').order_by('-created_at')
    paginator = Paginator(articles, 10)
    page = request.GET.get('page')
    page_obj = paginator.get_page(page)

    sidebar = get_sidebar_data()
    return render(request, 'blog/tag_list.html', {
        'tag': tag,
        'page_obj': page_obj,
        **sidebar
    })

def search(request):
    query = request.GET.get('q')
    if query:
        articles = Article.objects.filter(
            status='published',
            title__icontains=query
        ) | Article.objects.filter(
            status='published',
            content__icontains=query
        ) | Article.objects.filter(
            status='published',
            summary__icontains=query
        )
        articles = articles.distinct().order_by('-created_at')
    else:
        articles = Article.objects.none()

    paginator = Paginator(articles, 10)
    page = request.GET.get('page')
    page_obj = paginator.get_page(page)

    sidebar = get_sidebar_data()
    return render(request, 'blog/search.html', {
        'query': query,
        'page_obj': page_obj,
        **sidebar
    })

class ArticleFeed(Feed):
    title = getattr(settings, 'SITE_NAME', 'My Blog')
    link = "/"
    description = "一个基于 my-blog 的开源博客站点"

    def __call__(self, request, *args, **kwargs):
        # Django 6 的 Feed 不再把 request 挂在实例上，自己存一份给 enclosure 用
        self.request = request
        return super().__call__(request, *args, **kwargs)
    
    def items(self):
        return Article.objects.filter(status='published').order_by('-created_at')[:10]
    
    def item_title(self, item):
        return item.title
    
    def item_description(self, item):
        return item.summary
    
    def item_link(self, item):
        from django.urls import reverse
        return reverse('article_detail', args=[item.slug])
    
    def item_pubdate(self, item):
        return item.created_at
    
    def item_author_name(self, item):
        return item.author.username
    
    def item_category(self, item):
        if item.category:
            return item.category.name
        return None
    
    def feed_url(self):
        from django.urls import reverse
        return reverse('feed')
    
    def item_enclosure_url(self, item):
        if item.cover_image:
            return self.request.build_absolute_uri(item.cover_image.url)
        return None
    
    def item_enclosure_length(self, item):
        if item.cover_image:
            try:
                import os
                return os.path.getsize(item.cover_image.path)
            except:
                pass
        return 0
    
    def item_enclosure_mime_type(self, item):
        if item.cover_image:
            return 'image/jpeg'
        return None

