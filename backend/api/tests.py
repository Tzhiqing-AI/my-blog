from django.test import TestCase, override_settings
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework.status import (
    HTTP_200_OK, HTTP_201_CREATED, HTTP_204_NO_CONTENT, HTTP_400_BAD_REQUEST,
    HTTP_401_UNAUTHORIZED, HTTP_403_FORBIDDEN,
)
from blog.models import Article, Category, Tag
from comments.models import Comment
from guestbook.models import Message
from links.models import Link

User = get_user_model()


class RegistrationTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_register_success(self):
        response = self.client.post('/api/auth/register/', {
            'username': 'newuser',
            'email': 'new@example.com',
            'password': 'password123',
            'password_confirm': 'password123',
        })
        self.assertEqual(response.status_code, HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(username='newuser').exists())

    def test_register_password_mismatch(self):
        response = self.client.post('/api/auth/register/', {
            'username': 'newuser',
            'email': 'new@example.com',
            'password': 'password123',
            'password_confirm': 'different',
        })
        self.assertEqual(response.status_code, HTTP_400_BAD_REQUEST)

    def test_register_duplicate_username(self):
        User.objects.create_user('dupuser', 'dup@example.com', 'password123')
        response = self.client.post('/api/auth/register/', {
            'username': 'dupuser',
            'email': 'dup2@example.com',
            'password': 'password123',
            'password_confirm': 'password123',
        })
        self.assertEqual(response.status_code, HTTP_400_BAD_REQUEST)


class AuthenticationTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user('tester', 'test@example.com', 'password123')

    def test_login_success(self):
        response = self.client.post('/api/auth/login/', {
            'username': 'tester',
            'password': 'password123',
        })
        self.assertEqual(response.status_code, HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

    def test_login_failure(self):
        response = self.client.post('/api/auth/login/', {
            'username': 'tester',
            'password': 'wrongpassword',
        })
        self.assertEqual(response.status_code, HTTP_401_UNAUTHORIZED)

    def test_profile_requires_auth(self):
        response = self.client.get('/api/auth/profile/')
        self.assertEqual(response.status_code, HTTP_401_UNAUTHORIZED)

    def test_profile_returns_user_data(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get('/api/auth/profile/')
        self.assertEqual(response.status_code, HTTP_200_OK)
        self.assertEqual(response.data['username'], 'tester')

    def test_logout(self):
        self.client.force_authenticate(user=self.user)
        login_resp = self.client.post('/api/auth/login/', {
            'username': 'tester',
            'password': 'password123',
        })
        refresh = login_resp.data['refresh']
        response = self.client.post('/api/auth/logout/', {'refresh': str(refresh)})
        self.assertEqual(response.status_code, HTTP_200_OK)


class ArticleCRUDTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user('writer', 'writer@example.com', 'password123')
        self.category = Category.objects.create(name='Tech', slug='tech')
        self.tag = Tag.objects.create(name='Python', slug='python')
        self.article = Article.objects.create(
            title='Test Article', slug='test-article',
            content='Hello world', summary='A test',
            author=self.user, category=self.category, status='published',
        )
        self.article.tags.add(self.tag)

    def test_list_articles(self):
        response = self.client.get('/api/articles/')
        self.assertEqual(response.status_code, HTTP_200_OK)

    def test_retrieve_article(self):
        response = self.client.get(f'/api/articles/{self.article.pk}/')
        self.assertEqual(response.status_code, HTTP_200_OK)
        self.assertEqual(response.data['title'], 'Test Article')

    def test_create_article_requires_auth(self):
        response = self.client.post('/api/articles/', {
            'title': 'New', 'slug': 'new-article',
            'content': 'Content', 'summary': 'Summary', 'status': 'draft',
        })
        self.assertEqual(response.status_code, HTTP_401_UNAUTHORIZED)

    @override_settings(REST_FRAMEWORK={
        'DEFAULT_PERMISSION_CLASSES': [
            'rest_framework.permissions.IsAuthenticated',
        ],
    })
    def test_create_article(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.post('/api/articles/', {
            'title': 'New Article', 'slug': 'new-article',
            'content': 'Some content', 'summary': 'A summary',
            'category': self.category.id, 'status': 'published',
        })
        self.assertEqual(response.status_code, HTTP_201_CREATED)
        self.assertEqual(Article.objects.count(), 2)

    def test_update_article(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.put(f'/api/articles/{self.article.pk}/', {
            'title': 'Updated', 'slug': 'test-article',
            'content': 'Updated content', 'summary': 'Updated summary',
            'category': self.category.id, 'status': 'published',
        })
        self.assertEqual(response.status_code, HTTP_200_OK)
        self.article.refresh_from_db()
        self.assertEqual(self.article.title, 'Updated')

    def test_delete_article_requires_auth(self):
        response = self.client.delete(f'/api/articles/{self.article.pk}/')
        self.assertEqual(response.status_code, HTTP_401_UNAUTHORIZED)

    def test_delete_article(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.delete(f'/api/articles/{self.article.pk}/')
        self.assertEqual(response.status_code, HTTP_204_NO_CONTENT)
        self.assertFalse(Article.objects.filter(pk=self.article.pk).exists())

    def test_featured_articles(self):
        response = self.client.get('/api/articles/featured/')
        self.assertEqual(response.status_code, HTTP_200_OK)
        self.assertIsInstance(response.data, list)

    def test_view_count_increments(self):
        initial_count = self.article.view_count
        self.client.get(f'/api/articles/{self.article.pk}/')
        self.article.refresh_from_db()
        self.assertEqual(self.article.view_count, initial_count + 1)


class CommentApprovalTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user('commenter', 'c@example.com', 'password123')
        self.admin = User.objects.create_user('admin', 'a@example.com', 'password123', is_staff=True)
        self.article = Article.objects.create(
            title='Article', slug='article',
            content='Content', summary='Summary',
            author=self.user, status='published',
        )
        self.comment = Comment.objects.create(
            content='Pending comment', article=self.article,
            author=self.user, status='pending',
        )

    def test_create_comment(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.post('/api/comments/', {
            'content': 'New comment', 'article': self.article.id,
        })
        self.assertEqual(response.status_code, HTTP_201_CREATED)

    def test_approve_comment(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.post(f'/api/comments/{self.comment.id}/approve/')
        self.assertEqual(response.status_code, HTTP_200_OK)
        self.comment.refresh_from_db()
        self.assertEqual(self.comment.status, 'approved')

    def test_reject_comment(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.post(f'/api/comments/{self.comment.id}/reject/')
        self.assertEqual(response.status_code, HTTP_200_OK)
        self.comment.refresh_from_db()
        self.assertEqual(self.comment.status, 'rejected')

    def test_list_approved_comments(self):
        approved = Comment.objects.create(
            content='Approved', article=self.article,
            author=self.user, status='approved',
        )
        response = self.client.get(f'/api/comments/?article={self.article.id}')
        self.assertEqual(response.status_code, HTTP_200_OK)
        ids = [c['id'] for c in response.data['results']]
        self.assertIn(approved.id, ids)
        self.assertNotIn(self.comment.id, ids)
