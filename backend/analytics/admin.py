from django.contrib import admin
from .models import Visit

@admin.register(Visit)
class VisitAdmin(admin.ModelAdmin):
    list_display = ('ip_address', 'path', 'created_at')
    list_filter = ('created_at', 'path')
    search_fields = ('ip_address', 'path', 'user_agent')
    date_hierarchy = 'created_at'

