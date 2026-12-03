
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST

from shifts.models import Signup
from .models import Attendance

from auditlog.utils import log_activity


def can_manage_attendance(user):
    if user.is_superuser:
        return True

    profile = getattr(user, 'userprofile', None)

    return bool(
        profile and profile.role in [
            'ADMIN',
            'ORGANIZER',
            'ZONE_LEAD'
        ]
    )


@login_required
def attendance_list(request):

    manager = can_manage_attendance(request.user)

    attendance_records = Attendance.objects.select_related(
        'signup__volunteer',
        'signup__shift__event',
        'marked_by'
    )

    if not manager:
        attendance_records = attendance_records.filter(
            signup__volunteer=request.user
        )

    registered_signups = Signup.objects.none()

    if manager:
        registered_signups = Signup.objects.filter(
            status='REGISTERED'
        ).select_related(
            'volunteer',
            'shift__event'
        ).order_by('-signed_up_at')

    context = {
        'attendance_records': attendance_records,
        'registered_signups': registered_signups,
        'can_manage_attendance': manager,
    }

    return render(
        request,
        'attendance/attendance_list.html',
        context
    )


@login_required
@require_POST
def mark_attendance(request, signup_id):

    if not can_manage_attendance(request.user):
        messages.error(
            request,
            'You do not have permission to mark attendance.'
        )
        return redirect('attendance_list')

    signup = get_object_or_404(
        Signup,
        id=signup_id,
        status='REGISTERED'
    )

    status = request.POST.get('status')
    remarks = request.POST.get('remarks', '').strip()

    if status not in ['PRESENT', 'ABSENT']:
        messages.error(request, 'Invalid attendance status.')
        return redirect('attendance_list')

    attendance, created = Attendance.objects.update_or_create(
        signup=signup,
        defaults={
            'status': status,
            'remarks': remarks,
            'marked_by': request.user
        }
    )

    # SAVE ATTENDANCE ACTIVITY IN AUDIT HISTORY
    action_description = (
        'Marked' if created else 'Updated'
    )

    log_activity(
        request.user,
        'ATTENDANCE',
        f'{action_description} attendance for '
        f'{signup.volunteer.username} - '
        f'{signup.shift.title}: {status}'
    )

    messages.success(
        request,
        'Attendance saved successfully!'
    )

    return redirect('attendance_list')
