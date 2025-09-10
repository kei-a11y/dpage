from django.contrib import admin
from .models import Program, DownloadLink

@admin.register(Program)
class ProgramAdmin(admin.ModelAdmin):
    list_display = ('name', 'version', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('name', 'version')

@admin.register(DownloadLink)
class DownloadLinkAdmin(admin.ModelAdmin):
    list_display = ('program', 'recipient', 'token', 'created_at', 'expires_at', 'is_active', 'download_count')
    list_filter = ('is_active', 'created_at', 'expires_at', 'program')
    search_fields = ('recipient', 'token')
    readonly_fields = ('token', 'created_at', 'expires_at', 'download_count')
