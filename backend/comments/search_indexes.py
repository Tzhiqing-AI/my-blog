from haystack import indexes
from comments.models import Comment
from myblog.haystack_analyzer import cjk_analyzer

class CommentIndex(indexes.SearchIndex, indexes.Indexable):
    text = indexes.CharField(document=True, analyzer=cjk_analyzer)
    content = indexes.CharField(model_attr='content')

    def prepare_text(self, item):
        return item.content

    def get_model(self):
        return Comment

    def index_queryset(self, using=None):
        return self.get_model().objects.filter(status='approved')
