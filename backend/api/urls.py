from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .views import (
    UserRegistrationView, UserProfileView, UserCountView, UsernameCheckView, LogoutView,
    ArticleViewSet, CategoryViewSet, TagViewSet, PageViewSet,
    CommentViewSet, MessageViewSet, LinkViewSet,
    SearchView, StatsView, ImageUploadView, AvatarUploadView, ChangePasswordView,
    NotificationViewSet, DraftView, OAuthProvidersView, OAuthExchangeView
)

router = DefaultRouter()
router.register(r'articles', ArticleViewSet, basename='article')
router.register(r'categories', CategoryViewSet, basename='category')
router.register(r'tags', TagViewSet, basename='tag')
router.register(r'comments', CommentViewSet, basename='comment')
router.register(r'messages', MessageViewSet, basename='message')
router.register(r'links', LinkViewSet, basename='link')
router.register(r'pages', PageViewSet, basename='page')
router.register(r'notifications', NotificationViewSet, basename='notification')

urlpatterns = [
    path('', include(router.urls)),
    path('auth/register/', UserRegistrationView.as_view(), name='register'),
    path('auth/login/', TokenObtainPairView.as_view(), name='login'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('auth/logout/', LogoutView.as_view(), name='logout'),
    path('auth/profile/', UserProfileView.as_view(), name='profile'),
    path('auth/users/count/', UserCountView.as_view(), name='user-count'),
    path('auth/username-check/', UsernameCheckView.as_view(), name='username-check'),
    path('stats/', StatsView.as_view(), name='stats'),
    path('upload/image/', ImageUploadView.as_view(), name='image-upload'),
    path('upload/avatar/', AvatarUploadView.as_view(), name='avatar-upload'),
    path('auth/change-password/', ChangePasswordView.as_view(), name='change-password'),
    path('auth/oauth/providers/', OAuthProvidersView.as_view(), name='oauth-providers'),
    path('auth/oauth-exchange/', OAuthExchangeView.as_view(), name='oauth-exchange'),
    path('search/', SearchView.as_view(), name='search'),
    path('draft/', DraftView.as_view(), name='draft'),
]
