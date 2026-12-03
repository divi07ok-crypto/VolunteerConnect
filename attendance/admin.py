
from django.contrib import admin
from .models import Attendance


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'get_volunteer',
        'get_shift',
        'get_event',
        'status',
        'marked_by',
        'marked_at',
    )

    list_filter = (
        'status',
        'marked_at',
    )

    search_fields = (
        'signup__volunteer__username',
        'signup__shift__title',
        'signup__shift__event__title',
    )

    ordering = ('-marked_at',)

    list_per_page = 20

    @admin.display(description='Volunteer')
    def get_volunteer(self, obj):
        return obj.signup.volunteer.username

    @admin.display(description='Shift')
    def get_shift(self, obj):
        return obj.signup.shift.title

    @admin.display(description='Event')
    def get_event(self, obj):
        return obj.signup.shift.event.title
