from django.contrib import admin
from .models import URLGroup, URL, RotationLog

class URLInline(admin.TabularInline):
    model = URL
    extra = 1
    fields = ['url', 'title', 'weight', 'is_active']

@admin.register(URLGroup)
class URLGroupAdmin(admin.ModelAdmin):
    list_display = ['name', 'rotation_type', 'is_active', 'created_at']
    list_filter = ['rotation_type', 'is_active']
    search_fields = ['name', 'description']
    inlines = [URLInline]

@admin.register(URL)
class URLAdmin(admin.ModelAdmin):
    list_display = ['title', 'url', 'group', 'click_count', 'last_used', 'is_active']
    list_filter = ['group', 'is_active']
    search_fields = ['url', 'title']
    readonly_fields = ['click_count', 'last_used']

@admin.register(RotationLog)
class RotationLogAdmin(admin.ModelAdmin):
    list_display = ['url', 'ip_address', 'rotated_at']
    list_filter = ['rotated_at']
    readonly_fields = ['url', 'ip_address', 'user_agent', 'rotated_at']