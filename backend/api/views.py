from rest_framework import viewsets, status, generics, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny, IsAdminUser
from rest_framework.exceptions import PermissionDenied
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError
from django.contrib.auth import get_user_model
from django.db.models import F, Count, Q
from django.shortcuts import get_object_or_404
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters
from haystack.query import SearchQuerySet

from .serializers import (
    UserSerializer, UserRegistrationSerializer,
    ArticleListSerializer, ArticleDetailSerializer, ArticleCreateUpdateSerializer,
    CategorySerializer, TagSerializer, PageSerializer,
    CommentSerializer, CommentCreateSerializer,
    MessageSerializer, MessageCreateSerializer,
    LinkSerializer, NotificationSerializer
)
from blog.models import Article, Category, Tag, Favorite, Page
from comments.models import Comment, Notification
from guestbook.models import Message
from links.models import Link
from django.conf import settings
from django.shortcuts import redirect

User = get_user_model()


class OAuthProvidersView(generics.GenericAPIView):
    """GET /api/auth/oauth/providers/ —— 前端登录页据此显示哪些第三方登录按钮。"""
    permission_classes = [AllowAny]

    def get(self, request):
        return Response({'providers': list(settings.SOCIALACCOUNT_PROVIDERS.keys())})


class OAuthExchangeView(generics.GenericAPIView):
    """GET /api/auth/oauth-exchange/ —— allauth 回调成功（session 已登录）后，
    把 session 用户兑换成 JWT，带着 token 重定向回 SPA 登录页（token 放 URL fragment，不回传服务器）。"""
    permission_classes = [AllowAny]

    def get(self, request):
        return_url = settings.OAUTH_RETURN_URL
        if request.user.is_anonymous:
            # 未走完 OAuth（比如直接访问该端点）
            sep = '&' if '?' in return_url else '?'
            return redirect(f'{return_url}{sep}oauth=failed')
        from rest_framework_simplejwt.tokens import AccessToken, RefreshToken
        access = AccessToken.for_user(request.user)
        refresh = RefreshToken.for_user(request.user)
        # fragment 不回传服务器，SPA 登录页从 location.hash 取 token
        return redirect(f'{return_url}#access={access}&refresh={refresh}')

class AdminWritePermissionMixin:
    """Write actions require IsAdminUser, others AllowAny."""

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAdminUser()]
        return [AllowAny()]


class WritePermissionMixin:
    """DRY mixin: write actions require IsAuthenticated, others AllowAny."""

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAuthenticated()]
        return [AllowAny()]


class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Allows read-only access to anyone, but only the owner (author/creator) or an admin can perform write operations.
    """
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        # Check if the object has an 'author' or 'reg_author' attribute
        author = getattr(obj, 'author', getattr(obj, 'creator', None))
        return author == request.user or request.user.is_staff

class UserRegistrationView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response({
            'message': '注册成功',
            'user': UserSerializer(user).data
        }, status=status.HTTP_201_CREATED)

class UserCountView(generics.GenericAPIView):
    def get(self, request):
        return Response({'count': User.objects.count()})

class UsernameCheckView(generics.GenericAPIView):
    def get(self, request):
        username = request.query_params.get('username', '')
        if not username:
            return Response({'available': False, 'message': '请提供用户名'})
        exists = User.objects.filter(username=username).exists()
        return Response({
            'available': not exists,
            'message': '用户名已存在' if exists else '用户名可用'
        })

class StatsView(generics.GenericAPIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        from analytics.models import Visit, SearchLog
        from django.db.models import Count

        # Top 5 阅读量最高的文章
        top_articles = Article.objects.filter(status='published').order_by('-view_count')[:5]
        top_articles_data = [
            {'id': a.id, 'title': a.title, 'view_count': a.view_count}
            for a in top_articles
        ]

        # Top 10 搜索词
        top_searches = SearchLog.objects.values('query').annotate(
            count=Count('id')
        ).order_by('-count')[:10]
        top_searches_data = [
            {'query': s['query'], 'count': s['count']}
            for s in top_searches
        ]

        # 今日/本周/本月访问量
        from django.utils import timezone
        from datetime import timedelta

        today = timezone.now().date()
        week_ago = today - timedelta(days=7)
        month_ago = today - timedelta(days=30)

        return Response({
            'articles': Article.objects.filter(status='published').count(),
            'comments': Comment.objects.count(),
            'messages': Message.objects.count(),
            'users': User.objects.count(),
            'analytics': {
                'total_visits': Visit.objects.count(),
                'today_visits': Visit.objects.filter(created_at__date=today).count(),
                'week_visits': Visit.objects.filter(created_at__date__gte=week_ago).count(),
                'month_visits': Visit.objects.filter(created_at__date__gte=month_ago).count(),
            },
            'top_articles': top_articles_data,
            'top_searches': top_searches_data,
        })

class UserProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user

class LogoutView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data.get('refresh')
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
            return Response({'message': '登出成功'}, status=status.HTTP_200_OK)
        except TokenError:
            return Response({'error': 'Token无效'}, status=status.HTTP_400_BAD_REQUEST)

class ImageUploadView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated, IsAdminUser]
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

    def post(self, request):
        file = request.FILES.get('file')
        if not file:
            return Response({'error': '没有上传文件'}, status=status.HTTP_400_BAD_REQUEST)
        if not file.content_type.startswith('image/'):
            return Response({'error': '只能上传图片文件'}, status=status.HTTP_400_BAD_REQUEST)
        if file.size > self.MAX_FILE_SIZE:
            return Response({'error': '文件大小不能超过10MB'}, status=status.HTTP_400_BAD_REQUEST)
        from django.core.files.storage import default_storage
        import uuid
        ext = file.name.split('.')[-1]
        filename = f"images/{uuid.uuid4().hex}.{ext}"
        default_storage.save(filename, file)
        return Response({'url': f'/media/{filename}'}, status=status.HTTP_201_CREATED)

class AvatarUploadView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB

    def post(self, request):
        file = request.FILES.get('file')
        if not file:
            return Response({'error': '没有上传文件'}, status=status.HTTP_400_BAD_REQUEST)
        if not file.content_type.startswith('image/'):
            return Response({'error': '只能上传图片文件'}, status=status.HTTP_400_BAD_REQUEST)
        if file.size > self.MAX_FILE_SIZE:
            return Response({'error': '头像大小不能超过5MB'}, status=status.HTTP_400_BAD_REQUEST)
        request.user.avatar = file
        request.user.save(update_fields=['avatar'])
        return Response({'url': request.user.avatar.url}, status=status.HTTP_201_CREATED)

class ChangePasswordView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        old_password = request.data.get('old_password')
        new_password = request.data.get('new_password')
        if not old_password or not new_password:
            return Response({'error': '请填写所有字段'}, status=status.HTTP_400_BAD_REQUEST)
        if not request.user.check_password(old_password):
            return Response({'error': '当前密码错误'}, status=status.HTTP_400_BAD_REQUEST)
        request.user.set_password(new_password)
        request.user.save()
        return Response({'message': '密码修改成功'})

class ArticleViewSet(WritePermissionMixin, viewsets.ModelViewSet):
    queryset = Article.objects.filter(status='published')
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status']
    search_fields = ['title', 'content', 'summary']
    ordering_fields = ['created_at', 'view_count']
    throttle_scope = 'article'

    def get_queryset(self):
        queryset = Article.objects.select_related(
            'author', 'category'
        ).prefetch_related(
            'tags'
        ).annotate(
            _annotated_comments_count=Count('comments', filter=Q(comments__status='approved'))
        )
        # 管理员在后台需要看到草稿，游客和普通用户只看已发布
        if not self.request.user.is_staff:
            queryset = queryset.filter(status='published')

        # 分类/标签同时支持 id（数字）和 slug（前台链接使用）
        category = self.request.query_params.get('category')
        if category:
            if str(category).isdigit():
                queryset = queryset.filter(category_id=category)
            else:
                queryset = queryset.filter(category__slug=category)

        tag = self.request.query_params.get('tag')
        if tag:
            if str(tag).isdigit():
                queryset = queryset.filter(tags__id=tag)
            else:
                queryset = queryset.filter(tags__slug=tag)

        if category or tag:
            queryset = queryset.distinct()
        return queryset

    def get_object(self):
        # 兼容两种定位方式：纯数字按主键（后台编辑/点赞/收藏），
        # 非数字按 slug（前台文章详情与评论列表）
        lookup = self.kwargs.get(self.lookup_url_kwarg or self.lookup_field)
        queryset = self.filter_queryset(self.get_queryset())
        if lookup is not None and not str(lookup).isdigit():
            obj = get_object_or_404(queryset, slug=lookup)
        else:
            obj = get_object_or_404(queryset, pk=lookup)
        self.check_object_permissions(self.request, obj)
        return obj

    def get_permissions(self):
        if self.action in ['update', 'partial_update', 'destroy']:
            return [IsOwnerOrReadOnly()]
        return super().get_permissions()

    def get_serializer_class(self):
        if self.action == 'list':
            return ArticleListSerializer
        elif self.action in ['retrieve']:
            return ArticleDetailSerializer
        return ArticleCreateUpdateSerializer

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        # 单次查询完成 view_count 递增和返回
        Article.objects.filter(pk=instance.pk).update(view_count=F('view_count') + 1)
        instance.refresh_from_db()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def featured(self, request):
        articles = self.queryset.order_by('-view_count')[:5]
        serializer = ArticleListSerializer(articles, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def comments(self, request, pk=None):
        article = self.get_object()
        comments = Comment.objects.filter(article=article, status='approved', parent__isnull=True)
        serializer = CommentSerializer(comments, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def favorite(self, request, pk=None):
        article = self.get_object()
        favorite, created = Favorite.objects.get_or_create(user=request.user, article=article)
        if not created:
            favorite.delete()
            return Response({'favorited': False, 'message': '已取消收藏'})
        return Response({'favorited': True, 'message': '已收藏'})

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def like(self, request, pk=None):
        article = self.get_object()
        if article.liked_by.filter(id=request.user.id).exists():
            article.liked_by.remove(request.user)
            article.like_count = max(0, article.like_count - 1)
            article.save(update_fields=['like_count'])
            return Response({'liked': False, 'like_count': article.like_count, 'message': '已取消点赞'})
        article.liked_by.add(request.user)
        article.like_count += 1
        article.save(update_fields=['like_count'])
        return Response({'liked': True, 'like_count': article.like_count, 'message': '已点赞'})

class CategoryViewSet(AdminWritePermissionMixin, viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return Category.objects.annotate(
            _annotated_article_count=Count('article', filter=Q(article__status='published'))
        )

    def get_object(self):
        # 兼容数字 id 与 slug 两种定位方式
        lookup = self.kwargs.get(self.lookup_url_kwarg or self.lookup_field)
        queryset = self.filter_queryset(self.get_queryset())
        if lookup is not None and not str(lookup).isdigit():
            obj = get_object_or_404(queryset, slug=lookup)
        else:
            obj = get_object_or_404(queryset, pk=lookup)
        self.check_object_permissions(self.request, obj)
        return obj

class TagViewSet(AdminWritePermissionMixin, viewsets.ModelViewSet):
    queryset = Tag.objects.all()
    serializer_class = TagSerializer
    permission_classes = [AllowAny]

    def get_object(self):
        # 兼容数字 id 与 slug 两种定位方式
        lookup = self.kwargs.get(self.lookup_url_kwarg or self.lookup_field)
        queryset = self.filter_queryset(self.get_queryset())
        if lookup is not None and not str(lookup).isdigit():
            obj = get_object_or_404(queryset, slug=lookup)
        else:
            obj = get_object_or_404(queryset, pk=lookup)
        self.check_object_permissions(self.request, obj)
        return obj


class CommentViewSet(WritePermissionMixin, viewsets.ModelViewSet):
    queryset = Comment.objects.all()
    permission_classes = [AllowAny]
    throttle_scope = 'comment'

    def get_serializer_class(self):
        if self.action == 'create':
            return CommentCreateSerializer
        return CommentSerializer

    def get_queryset(self):
        # 管理员在后台需要看到全部状态的评论（含待审核/已拒绝）
        if self.request.user.is_authenticated and self.request.user.is_staff:
            queryset = Comment.objects.all()
            status_filter = self.request.query_params.get('status')
            if status_filter in ('pending', 'approved', 'rejected'):
                queryset = queryset.filter(status=status_filter)
            article_id = self.request.query_params.get('article')
            if article_id:
                queryset = queryset.filter(article_id=article_id)
            return queryset.select_related('author', 'article').prefetch_related('replies')

        queryset = Comment.objects.filter(status='approved', parent__isnull=True)
        article_id = self.request.query_params.get('article')
        if article_id:
            queryset = queryset.filter(article_id=article_id)
        return queryset.select_related('author').prefetch_related('replies')

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def approve(self, request, pk=None):
        try:
            comment = Comment.objects.select_for_update().get(pk=pk)
            was_approved = comment.status == 'approved'
            comment.status = 'approved'
            comment.save(update_fields=['status'])
            # 从待审核转为通过且是回复他人评论时，邮件提醒原评论者
            if not was_approved and comment.parent_id:
                from comments.notify import notify_comment_email
                notify_comment_email(comment)
            return Response({'message': '评论已批准'})
        except Comment.DoesNotExist:
            return Response({'error': '评论不存在'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def reject(self, request, pk=None):
        try:
            comment = Comment.objects.select_for_update().get(pk=pk)
            comment.status = 'rejected'
            comment.save(update_fields=['status'])
            return Response({'message': '评论已拒绝'})
        except Comment.DoesNotExist:
            return Response({'error': '评论不存在'}, status=status.HTTP_404_NOT_FOUND)

class MessageViewSet(WritePermissionMixin, viewsets.ModelViewSet):
    queryset = Message.objects.all()
    permission_classes = [AllowAny]
    throttle_scope = 'message'

    def get_serializer_class(self):
        if self.action == 'create':
            return MessageCreateSerializer
        return MessageSerializer

    def perform_create(self, serializer):
        if self.request.user.is_authenticated:
            serializer.save(author=self.request.user)
        else:
            raise PermissionDenied('需要登录后才能留言')

    def get_queryset(self):
        queryset = Message.objects.select_related('author')
        if not self.request.user.is_authenticated or not self.request.user.is_staff:
            queryset = queryset.filter(status='approved')
        else:
            status_filter = self.request.query_params.get('status')
            if status_filter in ('pending', 'approved', 'rejected'):
                queryset = queryset.filter(status=status_filter)
        return queryset

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def approve(self, request, pk=None):
        try:
            message = Message.objects.select_for_update().get(pk=pk)
            message.status = 'approved'
            message.save(update_fields=['status'])
            return Response({'message': '留言已批准'})
        except Message.DoesNotExist:
            return Response({'error': '留言不存在'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def reject(self, request, pk=None):
        try:
            message = Message.objects.select_for_update().get(pk=pk)
            message.status = 'rejected'
            message.save(update_fields=['status'])
            return Response({'message': '留言已拒绝'})
        except Message.DoesNotExist:
            return Response({'error': '留言不存在'}, status=status.HTTP_404_NOT_FOUND)

class LinkViewSet(AdminWritePermissionMixin, viewsets.ModelViewSet):
    queryset = Link.objects.all()
    serializer_class = LinkSerializer
    permission_classes = [AllowAny]


class PageViewSet(AdminWritePermissionMixin, viewsets.ModelViewSet):
    """独立页面：游客/普通用户只读，写需 admin。"""
    queryset = Page.objects.all()
    serializer_class = PageSerializer
    permission_classes = [AllowAny]

    def get_object(self):
        # 与 Article/Category/Tag 一致：数字按 pk，非数字按 slug
        lookup = self.kwargs.get(self.lookup_url_kwarg or self.lookup_field)
        queryset = self.filter_queryset(self.get_queryset())
        if lookup is not None and not str(lookup).isdigit():
            obj = get_object_or_404(queryset, slug=lookup)
        else:
            obj = get_object_or_404(queryset, pk=lookup)
        self.check_object_permissions(self.request, obj)
        return obj

    def perform_create(self, serializer):
        page = serializer.save()
        # 创建时 slug 未填则用 title 自动生成
        if not page.slug:
            from django.utils.text import slugify
            page.slug = slugify(page.title) or f'page-{page.pk}'
            page.save(update_fields=['slug'])

    def perform_update(self, serializer):
        page = serializer.save()
        if not page.slug:
            from django.utils.text import slugify
            page.slug = slugify(page.title) or f'page-{page.pk}'
            page.save(update_fields=['slug'])


class NotificationViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def mark_read(self, request, pk=None):
        try:
            notification = Notification.objects.get(pk=pk, user=request.user)
            notification.is_read = True
            notification.save(update_fields=['is_read'])
            return Response({'message': '已标记为已读'})
        except Notification.DoesNotExist:
            return Response({'error': '通知不存在'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated])
    def mark_all_read(self, request):
        self.get_queryset().update(is_read=True)
        return Response({'message': '全部已标记为已读'})

    @action(detail=False, methods=['get'])
    def unread_count(self, request):
        count = self.get_queryset().filter(is_read=False).count()
        return Response({'count': count})


class DraftView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ArticleCreateUpdateSerializer

    def get(self, request):
        draft_data = cache.get(f'draft_{request.user.id}')
        if draft_data:
            return Response(draft_data)
        return Response({'message': '暂无草稿'}, status=status.HTTP_404_NOT_FOUND)

    def post(self, request):
        data = request.data
        cache.set(f'draft_{request.user.id}', data, 3600 * 24)
        return Response({'message': '草稿已保存'})

    def delete(self, request):
        cache.delete(f'draft_{request.user.id}')
        return Response({'message': '草稿已清除'})


class SearchView(generics.ListAPIView):
    serializer_class = ArticleListSerializer
    permission_classes = [AllowAny]

    def get_serializer_context(self):
        # 高亮字段从 context['query'] 取搜索词
        ctx = super().get_serializer_context()
        ctx['query'] = self.request.query_params.get('q', '').strip()
        return ctx

    def get_queryset(self):
        query = self.request.query_params.get('q', '').strip()
        if query:
            # Haystack：content 是 document=True 字段（text）的查询别名
            search = SearchQuerySet().filter(content=query)
            ids = [result.pk for result in search[:100] if result.pk]
            # 记录搜索日志
            from analytics.models import SearchLog
            SearchLog.objects.create(query=query, result_count=len(ids))
            return Article.objects.filter(id__in=ids, status='published')
        return Article.objects.filter(status='published').none()
