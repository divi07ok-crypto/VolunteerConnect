
from django.contrib import admin
from .models import Announcement


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'title',
        'created_by',
        'created_at',
        'updated_at',
    )

    search_fields = (
        'title',
        'message',
        'created_by__username',
    )

    ordering = ('-created_at',)

    list_filter = ('created_at',)

    list_per_page = 20
