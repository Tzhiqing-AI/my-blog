from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Comment
from blog.models import Article

@login_required
def add_comment(request, article_id):
    if request.method == 'POST':
        content = request.POST.get('content')
        article = get_object_or_404(Article, id=article_id)
        
        Comment.objects.create(
            content=content,
            article=article,
            author=request.user,
            status='approved'  # 直接设置为已通过，实际项目中可能需要审核
        )
        
        return redirect('article_detail', slug=article.slug)
    return redirect('index')

