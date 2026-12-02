from rest_framework import serializers
from django.contrib.auth import get_user_model
from blog.models import Article, Category, Tag, Favorite, Page
from comments.models import Comment, Notification

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'avatar', 'bio', 'is_staff', 'date_joined', 'last_login']
        read_only_fields = ['id', 'is_staff', 'date_joined', 'last_login']

class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'password_confirm']

    def validate(self, data):
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError({'password_confirm': '两次密码不一致'})
        return data

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data.get('email', ''),
            password=validated_data['password']
        )
        return user

class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ['id', 'name', 'slug', 'created_at']
        read_only_fields = ['id', 'created_at']

class CategorySerializer(serializers.ModelSerializer):
    article_count = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'article_count', 'created_at']
        read_only_fields = ['id', 'created_at']

    def get_article_count(self, obj):
        # 优先使用 ViewSet annotate 的值，避免 N+1
        if hasattr(obj, '_annotated_article_count'):
            return obj._annotated_article_count
        return obj.article_set.filter(status='published').count()

class ArticleListSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    is_favorited = serializers.SerializerMethodField()
    is_liked = serializers.SerializerMethodField()
    highlighted_title = serializers.SerializerMethodField()
    highlighted_summary = serializers.SerializerMethodField()

    class Meta:
        model = Article
        fields = ['id', 'title', 'slug', 'summary', 'cover_image', 'author',
                  'category', 'category_name', 'tags', 'status', 'view_count',
                  'like_count', 'is_featured', 'is_pinned',
                  'is_favorited', 'is_liked', 'highlighted_title', 'highlighted_summary',
                  'created_at', 'updated_at']
        read_only_fields = ['view_count', 'like_count', 'is_featured', 'is_pinned', 'created_at', 'updated_at']

    def get_is_favorited(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.is_favorited_by(request.user)
        return False

    def get_is_liked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.is_liked_by(request.user)
        return False

    def get_highlighted_title(self, obj):
        from .highlight import highlight_text
        return highlight_text(obj.title, self.context.get('query', ''))

    def get_highlighted_summary(self, obj):
        from .highlight import highlight_text
        return highlight_text(obj.summary, self.context.get('query', ''))

    def to_representation(self, instance):
        data = super().to_representation(instance)
        # 插件钩子：reading_time 等插件在此往输出里追加字段
        from plugins import apply_article_hooks
        return apply_article_hooks(data, instance, self.context)


class ArticleDetailSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    category = CategorySerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    content_html = serializers.SerializerMethodField()
    comments_count = serializers.SerializerMethodField()
    is_favorited = serializers.SerializerMethodField()
    is_liked = serializers.SerializerMethodField()

    class Meta:
        model = Article
        fields = ['id', 'title', 'slug', 'content', 'content_html', 'summary',
                  'cover_image', 'author', 'category', 'category_name', 'tags',
                  'status', 'view_count', 'like_count', 'is_featured', 'is_pinned',
                  'is_favorited', 'is_liked', 'comments_count', 'created_at', 'updated_at']
        read_only_fields = ['view_count', 'like_count', 'is_featured', 'is_pinned', 'created_at', 'updated_at']

    def get_content_html(self, obj):
        return obj.content_html

    def get_comments_count(self, obj):
        # 优先使用 ViewSet annotate 的值，避免 N+1
        if hasattr(obj, '_annotated_comments_count'):
            return obj._annotated_comments_count
        return obj.comment_set.filter(status='approved').count()

    def get_is_favorited(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.is_favorited_by(request.user)
        return False

    def get_is_liked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.is_liked_by(request.user)
        return False

    def to_representation(self, instance):
        data = super().to_representation(instance)
        # 插件钩子：与列表序列化器共用同一套扩展机制
        from plugins import apply_article_hooks
        return apply_article_hooks(data, instance, self.context)

class ArticleCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Article
        fields = ['title', 'slug', 'content', 'summary', 'cover_image',
                  'category', 'tags', 'status', 'is_featured', 'is_pinned']
        extra_kwargs = {'author': {'read_only': True}}

    def validate_slug(self, value):
        queryset = Article.objects.filter(slug=value)
        if self.instance:
            queryset = queryset.exclude(pk=self.instance.pk)
        if queryset.exists():
            raise serializers.ValidationError('该别名已被使用')
        return value

    def create(self, validated_data):
        validated_data['author'] = self.context['request'].user
        tags_data = validated_data.pop('tags', [])
        article = Article.objects.create(**validated_data)
        if tags_data:
            article.tags.set(tags_data)
        return article

    def update(self, instance, validated_data):
        tags_data = validated_data.pop('tags', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if tags_data is not None:
            instance.tags.set(tags_data)
        return instance

from comments.models import Comment
from guestbook.models import Message
from links.models import Link

class CommentSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    replies = serializers.SerializerMethodField()
    article_title = serializers.CharField(source='article.title', read_only=True)

    class Meta:
        model = Comment
        fields = ['id', 'content', 'article', 'article_title', 'author',
                  'parent', 'replies', 'status', 'created_at', 'updated_at']
        read_only_fields = ['author', 'created_at', 'updated_at']

    def get_replies(self, obj):
        # 使用 prefetched 的 replies，避免 N+1 查询
        replies = getattr(obj, '_prefetched_objects_cache', {}).get('replies')
        if replies is not None:
            # prefetch 时未过滤 status，需要在此过滤
            approved_replies = [r for r in replies if r.status == 'approved']
            return CommentSerializer(approved_replies, many=True).data
        return CommentSerializer(obj.replies.filter(status='approved'), many=True).data

class CommentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = ['content', 'article', 'parent']

    def validate_parent(self, value):
        if value is None:
            return value
        depth = 0
        current = value
        while current is not None:
            depth += 1
            if depth >= 3:
                raise serializers.ValidationError('回复层级不能超过3层')
            current = current.parent
        return value

    def create(self, validated_data):
        validated_data['author'] = self.context['request'].user
        return super().create(validated_data)

class MessageSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)

    class Meta:
        model = Message
        fields = ['id', 'content', 'author', 'status', 'created_at', 'updated_at']
        read_only_fields = ['author', 'created_at', 'updated_at']

class MessageCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = ['content']

    def create(self, validated_data):
        validated_data['author'] = self.context['request'].user
        return super().create(validated_data)

class LinkSerializer(serializers.ModelSerializer):
    class Meta:
        model = Link
        fields = ['id', 'name', 'url', 'description', 'order', 'created_at']
        read_only_fields = ['id', 'created_at']


class PageSerializer(serializers.ModelSerializer):
    content_html = serializers.SerializerMethodField()

    class Meta:
        model = Page
        fields = ['id', 'title', 'slug', 'content', 'content_html', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_content_html(self, obj):
        return obj.content_html

class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ['id', 'notification_type', 'content', 'is_read',
                  'related_article', 'related_comment', 'created_at']
        read_only_fields = ['id', 'notification_type', 'content', 'related_article', 'related_comment', 'created_at']
