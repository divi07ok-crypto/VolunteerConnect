
from django.contrib import admin
from .models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'user',
        'action',
        'description',
        'timestamp',
    )

    list_filter = (
        'action',
        'timestamp',
    )

    search_fields = (
        'user__username',
        'description',
        'action',
    )

    ordering = ('-timestamp',)

    readonly_fields = (
        'user',
        'action',
        'description',
        'timestamp',
    )

    list_per_page = 20
