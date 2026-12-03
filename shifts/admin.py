
from django.contrib import admin
from .models import Shift


@admin.register(Shift)
class ShiftAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'event',
        'start_time',
        'end_time',
        'capacity',
        'created_by'
    )

    list_filter = ('event', 'start_time')

    search_fields = ('title', 'event__title')
