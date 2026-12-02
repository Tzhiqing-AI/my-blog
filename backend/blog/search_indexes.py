from haystack import indexes
from blog.models import Article, Category, Tag
from myblog.haystack_analyzer import cjk_analyzer

class ArticleIndex(indexes.SearchIndex, indexes.Indexable):
    text = indexes.CharField(document=True, analyzer=cjk_analyzer)
    title = indexes.CharField(model_attr='title')
    summary = indexes.CharField(model_attr='summary')

    def prepare_text(self, item):
        return f"{item.title} {item.summary} {item.content}"

    def get_model(self):
        return Article

    def index_queryset(self, using=None):
        return self.get_model().objects.filter(status='published')
