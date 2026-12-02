from django.contrib import admin
from .models import Message

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('author', 'content', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('author__username', 'content')
    actions = ['approve_messages', 'reject_messages']
    
    def approve_messages(self, request, queryset):
        queryset.update(status='approved')
    
    def reject_messages(self, request, queryset):
        queryset.update(status='rejected')
    
    approve_messages.short_description = '批准选中的留言'
    reject_messages.short_description = '拒绝选中的留言'

