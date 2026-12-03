
from django.contrib import admin
from .models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'get_email',
        'role',
        'phone',
        'created_at',
    )

    list_filter = (
        'role',
        'created_at',
    )

    search_fields = (
        'user__username',
        'user__email',
        'phone',
    )

    ordering = ('-created_at',)

    list_per_page = 20

    @admin.display(description='Email')
    def get_email(self, obj):
        return obj.user.email
