from django.contrib import admin
from .models import Link

@admin.register(Link)
class LinkAdmin(admin.ModelAdmin):
    list_display = ('name', 'url', 'order', 'created_at')
    list_editable = ('order',)
    search_fields = ('name', 'url', 'description')

