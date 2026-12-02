from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Message
from links.models import Link
from blog.models import Category, Tag

# 显示留言板
def guestbook(request):
    # 获取已批准的留言
    messages_list = Message.objects.filter(status='approved').order_by('-created_at')
    
    # 侧边栏数据
    categories = Category.objects.all()
    tags = Tag.objects.all()
    links = Link.objects.all()
    
    if request.method == 'POST':
        if not request.user.is_authenticated:
            messages.error(request, '请先登录再留言')
            return redirect('guestbook')
        
        content = request.POST.get('content')
        if not content:
            messages.error(request, '留言内容不能为空')
            return redirect('guestbook')
        
        # 创建留言
        Message.objects.create(
            author=request.user,
            content=content
        )
        messages.success(request, '留言已提交，等待审核')
        return redirect('guestbook')
    
    return render(request, 'guestbook/guestbook.html', {
        'messages_list': messages_list,
        'categories': categories,
        'tags': tags,
        'links': links
    })

