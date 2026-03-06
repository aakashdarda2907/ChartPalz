from django.contrib import admin
from .models import UserProfile, Chart, BlockedIP

admin.site.register(UserProfile)

@admin.register(Chart)
class ChartAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'node_color', 'created_at', 'updated_at')
    search_fields = ('title', 'algorithm_text', 'user__username')
    list_filter = ('created_at', 'user')

@admin.register(BlockedIP)
class BlockedIPAdmin(admin.ModelAdmin):
    list_display = ('ip', 'permanently_blocked', 'request_count', 'window_start', 'first_seen', 'last_seen')
    list_filter = ('permanently_blocked',)
    search_fields = ('ip',)
    ordering = ('-last_seen',)