
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.db import transaction

from .forms import ShiftForm
from .models import Shift, Signup

from auditlog.utils import log_activity


# CREATE NEW SHIFT
@login_required
def create_shift(request):
    if request.method == 'POST':
        form = ShiftForm(request.POST)

        if form.is_valid():
            shift = form.save(commit=False)
            shift.created_by = request.user
            shift.save()

            log_activity(
                request.user,
                'CREATE',
                f'Created shift: {shift.title} for event: {shift.event.title}'
            )

            messages.success(request, 'Shift created successfully!')
            return redirect('shift_list')
    else:
        form = ShiftForm()

    return render(request, 'shifts/create_shift.html', {'form': form})


# EDIT EXISTING SHIFT
@login_required
def edit_shift(request, shift_id):
    shift = get_object_or_404(Shift, id=shift_id)

    if request.method == 'POST':
        form = ShiftForm(request.POST, instance=shift)

        if form.is_valid():
            updated_shift = form.save()

            log_activity(
                request.user,
                'UPDATE',
                f'Updated shift: {updated_shift.title}'
            )

            messages.success(request, 'Shift updated successfully!')
            return redirect('shift_list')
    else:
        form = ShiftForm(instance=shift)

    return render(request, 'shifts/edit_shift.html', {
        'form': form,
        'shift': shift
    })


# DELETE SHIFT
@login_required
def delete_shift(request, shift_id):
    shift = get_object_or_404(Shift, id=shift_id)

    # Only the shift creator can delete it
    if shift.created_by != request.user:
        messages.error(request, 'You are not allowed to delete this shift!')
        return redirect('shift_list')

    if request.method == 'POST':
        shift_title = shift.title

        log_activity(
            request.user,
            'DELETE',
            f'Deleted shift: {shift_title}'
        )

        shift.delete()

        messages.success(request, 'Shift deleted successfully!')
        return redirect('shift_list')

    return render(request, 'shifts/confirm_delete.html', {
        'shift': shift
    })


# DISPLAY AVAILABLE SHIFTS
@login_required
def shift_list(request):
    shifts = Shift.objects.select_related(
        'event',
        'created_by'
    ).prefetch_related(
        'signups'
    ).order_by('start_time')

    registered_shift_ids = Signup.objects.filter(
        volunteer=request.user,
        status='REGISTERED'
    ).values_list('shift_id', flat=True)

    return render(request, 'shifts/shift_list.html', {
        'shifts': shifts,
        'registered_shift_ids': list(registered_shift_ids)
    })


# VOLUNTEER SHIFT REGISTRATION
@login_required
@require_POST
def signup_for_shift(request, shift_id):
    with transaction.atomic():
        shift = get_object_or_404(
            Shift.objects.select_for_update(),
            id=shift_id
        )

        signup = Signup.objects.filter(
            volunteer=request.user,
            shift=shift
        ).first()

        if signup and signup.status == 'REGISTERED':
            messages.warning(
                request,
                'You have already registered for this shift!'
            )
            return redirect('shift_list')

        registered_count = Signup.objects.filter(
            shift=shift,
            status='REGISTERED'
        ).count()

        if registered_count >= shift.capacity:
            messages.error(
                request,
                'Sorry! This shift is already full.'
            )
            return redirect('shift_list')

        if signup:
            signup.status = 'REGISTERED'
            signup.save()
        else:
            Signup.objects.create(
                volunteer=request.user,
                shift=shift,
                status='REGISTERED'
            )

        log_activity(
            request.user,
            'REGISTER',
            f'Registered for shift: {shift.title}'
        )

    messages.success(
        request,
        'Successfully registered for the shift!'
    )
    return redirect('my_shifts')


# DISPLAY MY REGISTERED SHIFTS
@login_required
def my_shifts(request):
    signups = Signup.objects.filter(
        volunteer=request.user,
        status='REGISTERED'
    ).select_related(
        'shift',
        'shift__event'
    ).order_by('shift__start_time')

    return render(request, 'shifts/my_shifts.html', {
        'signups': signups
    })


# CANCEL SHIFT REGISTRATION
@login_required
@require_POST
def cancel_signup(request, signup_id):
    signup = get_object_or_404(
        Signup,
        id=signup_id,
        volunteer=request.user,
        status='REGISTERED'
    )

    shift_title = signup.shift.title
    signup.status = 'CANCELLED'
    signup.save()

    log_activity(
        request.user,
        'CANCEL',
        f'Cancelled registration for shift: {shift_title}'
    )

    messages.success(
        request,
        'Your shift registration has been cancelled.'
    )
    return redirect('my_shifts')
