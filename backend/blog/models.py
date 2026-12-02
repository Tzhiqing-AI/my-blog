from django.db import models
from django.contrib.auth import get_user_model
from django.core.cache import cache
import markdown
import bleach
from ckeditor.fields import RichTextField

User = get_user_model()

class Category(models.Model):
    name = models.CharField(max_length=50, verbose_name='分类名称')
    slug = models.SlugField(max_length=50, unique=True, verbose_name='分类别名')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    
    class Meta:
        verbose_name = '分类'
        verbose_name_plural = '分类'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name

class Tag(models.Model):
    name = models.CharField(max_length=50, verbose_name='标签名称')
    slug = models.SlugField(max_length=50, unique=True, verbose_name='标签别名')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    
    class Meta:
        verbose_name = '标签'
        verbose_name_plural = '标签'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name

def render_content_html(content):
    """markdown 渲染 + bleach 白名单清洗，Article/Page 共用。"""
    raw_html = markdown.markdown(content, extensions=[
        'markdown.extensions.extra',
        'markdown.extensions.codehilite',
        'markdown.extensions.toc',
    ])
    return bleach.clean(raw_html, tags=[
        'p', 'br', 'strong', 'em', 'b', 'i', 'u', 's',
        'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
        'ul', 'ol', 'li', 'blockquote', 'pre', 'code',
        'a', 'img', 'table', 'thead', 'tbody', 'tr', 'th', 'td',
        'hr', 'span', 'div',
    ], attributes={
        'a': ['href', 'title', 'target', 'rel'],
        'img': ['src', 'alt', 'title', 'width', 'height'],
        'code': ['class'],
        'pre': ['class'],
        'span': ['class'],
        'div': ['class'],
        'td': ['colspan', 'rowspan'],
        'th': ['colspan', 'rowspan'],
    }, strip=True)


class Article(models.Model):
    STATUS_CHOICES = (
        ('draft', '草稿'),
        ('published', '已发布'),
    )

    title = models.CharField(max_length=200, verbose_name='标题')
    slug = models.SlugField(max_length=200, unique=True, verbose_name='文章别名')
    content = RichTextField(verbose_name='内容')
    summary = models.TextField(max_length=500, verbose_name='摘要')
    cover_image = models.ImageField(upload_to='articles/', null=True, blank=True, verbose_name='封面图')
    author = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='作者')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='分类')
    tags = models.ManyToManyField(Tag, blank=True, verbose_name='标签')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='draft', verbose_name='状态')
    view_count = models.PositiveIntegerField(default=0, verbose_name='阅读量')
    like_count = models.PositiveIntegerField(default=0, verbose_name='点赞数')
    is_featured = models.BooleanField(default=False, verbose_name='精选')
    is_pinned = models.BooleanField(default=False, verbose_name='置顶')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    favorited_by = models.ManyToManyField(User, related_name='favorites', through='Favorite', blank=True)
    liked_by = models.ManyToManyField(User, related_name='liked_articles', blank=True)

    class Meta:
        verbose_name = '文章'
        verbose_name_plural = '文章'
        ordering = ['-is_pinned', '-created_at']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('article_detail', kwargs={'slug': self.slug})

    @property
    def content_html(self):
        cache_key = f'article_content_{self.id}_{self.updated_at.timestamp() if self.updated_at else 0}'
        html = cache.get(cache_key)
        if html is None:
            html = render_content_html(self.content)
            cache.set(cache_key, html, 3600)
        return html

    def is_favorited_by(self, user):
        if user.is_anonymous:
            return False
        return self.favorite_set.filter(user=user).exists()

    def is_liked_by(self, user):
        if user.is_anonymous:
            return False
        return self.liked_by.filter(id=user.id).exists()


class Favorite(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    article = models.ForeignKey(Article, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['user', 'article']
        ordering = ['-created_at']


class Page(models.Model):
    """独立页面（关于/联系等），与文章分离：不进分类/标签/搜索，可自由路由。"""
    title = models.CharField(max_length=200, verbose_name='标题')
    slug = models.SlugField(max_length=200, unique=True, blank=True, verbose_name='别名', help_text='留空则按标题自动生成')
    content = RichTextField(blank=True, verbose_name='内容')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '页面'
        verbose_name_plural = '页面'
        ordering = ['title']

    def __str__(self):
        return self.title

    @property
    def content_html(self):
        # 页面不常变，不做缓存（文章有缓存是因为首页/详情页访问频率高）
        return render_content_html(self.content)
