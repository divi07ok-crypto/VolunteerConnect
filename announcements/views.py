
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST

from .models import Announcement
from .forms import AnnouncementForm
from auditlog.utils import log_activity


def can_manage_announcements(user):
    if user.is_superuser:
        return True

    profile = getattr(user, 'userprofile', None)

    return bool(
        profile and profile.role in ['ADMIN', 'ORGANIZER']
    )


@login_required
def announcement_list(request):

    announcements = Announcement.objects.select_related(
        'created_by'
    ).all()

    context = {
        'announcements': announcements,
        'can_manage_announcements': can_manage_announcements(request.user),
    }

    return render(
        request,
        'announcements/announcement_list.html',
        context
    )


@login_required
def create_announcement(request):

    if not can_manage_announcements(request.user):
        messages.error(
            request,
            'You do not have permission to create announcements.'
        )
        return redirect('announcement_list')

    if request.method == 'POST':
        form = AnnouncementForm(request.POST)

        if form.is_valid():
            announcement = form.save(commit=False)
            announcement.created_by = request.user
            announcement.save()

            log_activity(
                request.user,
                'CREATE',
                f'Created announcement: {announcement.title}'
            )

            messages.success(
                request,
                'Announcement published successfully!'
            )

            return redirect('announcement_list')

    else:
        form = AnnouncementForm()

    return render(
        request,
        'announcements/create_announcement.html',
        {'form': form}
    )


@login_required
@require_POST
def delete_announcement(request, announcement_id):

    if not can_manage_announcements(request.user):
        messages.error(
            request,
            'You do not have permission to delete announcements.'
        )
        return redirect('announcement_list')

    announcement = get_object_or_404(
        Announcement,
        id=announcement_id
    )

    announcement_title = announcement.title

    announcement.delete()

    log_activity(
        request.user,
        'DELETE',
        f'Deleted announcement: {announcement_title}'
    )

    messages.success(
        request,
        'Announcement deleted successfully!'
    )

    return redirect('announcement_list')
