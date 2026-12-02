"""新功能测试：插件系统 / 搜索高亮 / 页面 / OAuth / 评论邮件通知。"""
from unittest.mock import patch

from django.test import TestCase, SimpleTestCase, override_settings
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework.status import (
    HTTP_200_OK, HTTP_201_CREATED, HTTP_401_UNAUTHORIZED,
)

from blog.models import Article, Page
from comments.models import Comment
from api.highlight import highlight_text

User = get_user_model()


def make_article(author, slug='a', **kw):
    defaults = dict(title='T', content='c', summary='s', status='published')
    defaults.update(kw)
    return Article.objects.create(author=author, slug=slug, **defaults)


class HighlightTests(SimpleTestCase):
    def test_cjk_substring(self):
        self.assertEqual(highlight_text('CKEditor 编辑器', '编辑器'), 'CKEditor <mark>编辑器</mark>')

    def test_english_word_boundary(self):
        # ckeditor5 里的 ckeditor 不是独立单词，不命中
        self.assertEqual(highlight_text('the ckeditor5 tool', 'ckeditor'), 'the ckeditor5 tool')
        self.assertEqual(highlight_text('Django REST Framework', 'rest'), 'Django <mark>REST</mark> Framework')

    def test_mixed_query(self):
        self.assertEqual(highlight_text('用 Vue 写博客', 'vue 博客'), '用 <mark>Vue</mark> 写<mark>博客</mark>')

    def test_no_query(self):
        self.assertEqual(highlight_text('abc', ''), 'abc')
        self.assertEqual(highlight_text('', 'x'), '')

    def test_no_double_wrapping(self):
        # 替换结果不会被二次扫描，多次命中互不嵌套
        self.assertEqual(highlight_text('博客 博客 博客', '博客'), '<mark>博客</mark> <mark>博客</mark> <mark>博客</mark>')


class PluginTests(TestCase):
    """reading_time 插件通过注册钩子给 API 输出追加字段（核心零改动）。"""

    def test_articles_api_contains_reading_time(self):
        user = User.objects.create_user('rt', 'rt@e.com', 'pw')
        make_article(user, slug='rt', content='你好世界。' * 100)
        data = APIClient().get('/api/articles/').json()
        self.assertIn('reading_time', data['results'][0])
        self.assertIsInstance(data['results'][0]['reading_time'], int)


class PageAPITests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user('adm', 'a@e.com', 'pw', is_staff=True)
        self.member = User.objects.create_user('m1', 'm@e.com', 'pw')
        self.client = APIClient()

    def test_admin_creates_page_with_auto_slug(self):
        self.client.force_authenticate(self.admin)
        r = self.client.post('/api/pages/', {'title': '关于我', 'content': '**hi**'}, format='json')
        self.assertEqual(r.status_code, HTTP_201_CREATED)
        page = Page.objects.get()
        self.assertTrue(page.slug)  # 中文标题 slugify 为空 → 回退 page-{pk}
        self.assertEqual(page.slug, f'page-{page.pk}')

    def test_anon_read_by_slug_and_admin_write_only(self):
        self.client.force_authenticate(self.admin)
        r = self.client.post('/api/pages/', {'title': 'P', 'slug': 'about', 'content': 'x'}, format='json')
        self.assertEqual(r.status_code, HTTP_201_CREATED)

        anon = APIClient()
        r2 = anon.get('/api/pages/about/')
        self.assertEqual(r2.status_code, HTTP_200_OK)
        self.assertIn('x', r2.data['content_html'])
        r3 = anon.post('/api/pages/', {'title': 'nope'}, format='json')
        self.assertEqual(r3.status_code, HTTP_401_UNAUTHORIZED)

    def test_duplicate_slug_rejected(self):
        self.client.force_authenticate(self.admin)
        self.client.post('/api/pages/', {'title': 'A', 'slug': 'dup', 'content': 'x'}, format='json')
        r = self.client.post('/api/pages/', {'title': 'B', 'slug': 'dup', 'content': 'y'}, format='json')
        self.assertEqual(r.status_code, 400)


class OAuthTests(TestCase):
    def test_providers_endpoint(self):
        r = APIClient().get('/api/auth/oauth/providers/')
        self.assertEqual(r.status_code, HTTP_200_OK)
        self.assertEqual(r.json()['providers'], [])

    @override_settings(SOCIALACCOUNT_PROVIDERS={'github': {'APP': {'client_id': 'x', 'secret': 'y'}}})
    def test_github_login_redirects_to_provider(self):
        r = APIClient().get('/oauth/github/login/')
        self.assertEqual(r.status_code, 302)
        self.assertIn('github.com', r.headers['Location'])

    def test_exchange_requires_session_login(self):
        r = APIClient().get('/api/auth/oauth-exchange/')
        self.assertEqual(r.status_code, 302)
        self.assertIn('oauth=failed', r.headers['Location'])

    def test_exchange_issues_jwt_and_redirects(self):
        user = User.objects.create_user('oauthu', 'o@e.com', 'pw')
        client = APIClient()
        client.force_login(user)
        r = client.get('/api/auth/oauth-exchange/')
        self.assertEqual(r.status_code, 302)
        location = r.headers['Location']
        self.assertTrue(location.startswith('/login#access='), location)
        self.assertIn('&refresh=', location)


class CommentEmailNotifyTests(TestCase):
    """评论邮件通知：回复通过时给原评论者发邮件（best-effort，失败不影响主流程）。"""

    def setUp(self):
        self.user1 = User.objects.create_user('u1', 'u1@example.com', 'pw')
        self.user2 = User.objects.create_user('u2', 'u2@example.com', 'pw')
        self.article = make_article(self.user1, slug='a1')

    def test_approved_reply_emails_original_author(self):
        with patch('comments.notify.send_mail') as m:
            parent = Comment.objects.create(article=self.article, author=self.user1, content='parent', status='approved')
            Comment.objects.create(article=self.article, author=self.user2, parent=parent, content='reply', status='approved')
        m.assert_called_once()
        recipients = m.call_args[0][3]
        self.assertEqual(recipients, ['u1@example.com'])

    def test_own_reply_not_mailed(self):
        with patch('comments.notify.send_mail') as m:
            parent = Comment.objects.create(article=self.article, author=self.user2, content='p', status='approved')
            Comment.objects.create(article=self.article, author=self.user2, parent=parent, content='r', status='approved')
        m.assert_not_called()

    def test_approve_action_sends_email_once(self):
        admin = User.objects.create_user('adm2', 'adm2@e.com', 'pw', is_staff=True)
        parent = Comment.objects.create(article=self.article, author=self.user1, content='p', status='approved')
        reply = Comment.objects.create(article=self.article, author=self.user2, parent=parent, content='r', status='pending')
        client = APIClient()
        client.force_authenticate(admin)
        with patch('comments.notify.send_mail') as m:
            r = client.post(f'/api/comments/{reply.id}/approve/')
            self.assertEqual(r.status_code, HTTP_200_OK)
            m.assert_called_once()
        # 重复审核不应重复发信
        with patch('comments.notify.send_mail') as m2:
            r2 = client.post(f'/api/comments/{reply.id}/approve/')
            self.assertEqual(r2.status_code, HTTP_200_OK)
            m2.assert_not_called()
