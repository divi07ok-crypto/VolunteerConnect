
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q

from .models import Event
from .forms import EventForm

from auditlog.utils import log_activity


# CHECK EVENT MANAGEMENT PERMISSION
def can_manage_events(user):
    if user.is_superuser:
        return True

    profile = getattr(user, 'userprofile', None)

    if profile and profile.role in ['ADMIN', 'ORGANIZER']:
        return True

    return False


# DISPLAY, SEARCH AND FILTER EVENTS
@login_required
def event_list(request):

    events = Event.objects.select_related(
        'created_by'
    ).order_by('start_date')

    search_query = request.GET.get('search', '').strip()

    if search_query:
        events = events.filter(
            Q(title__icontains=search_query) |
            Q(location__icontains=search_query) |
            Q(description__icontains=search_query)
        )

    selected_status = request.GET.get('status', '').strip()

    valid_statuses = [
        choice[0] for choice in Event.STATUS_CHOICES
    ]

    if selected_status in valid_statuses:
        events = events.filter(status=selected_status)
    else:
        selected_status = ''

    context = {
        'events': events,
        'can_create_event': can_manage_events(request.user),
        'search_query': search_query,
        'selected_status': selected_status,
        'status_choices': Event.STATUS_CHOICES,
    }

    return render(
        request,
        'events/event_list.html',
        context
    )


# CREATE NEW EVENT
@login_required
def create_event(request):

    if not can_manage_events(request.user):
        messages.error(
            request,
            'You do not have permission to create events.'
        )
        return redirect('event_list')

    if request.method == 'POST':

        form = EventForm(request.POST)

        if form.is_valid():

            event = form.save(commit=False)

            if event.end_date <= event.start_date:
                form.add_error(
                    'end_date',
                    'End date and time must be after the start date and time.'
                )

            else:
                event.created_by = request.user
                event.save()

                log_activity(
                    request.user,
                    'CREATE',
                    f'Created event: {event.title}'
                )

                messages.success(
                    request,
                    'Event created successfully!'
                )

                return redirect('event_list')

    else:
        form = EventForm()

    return render(
        request,
        'events/create_event.html',
        {'form': form}
    )


# EDIT EXISTING EVENT
@login_required
def edit_event(request, event_id):

    if not can_manage_events(request.user):
        messages.error(
            request,
            'You do not have permission to edit events.'
        )
        return redirect('event_list')

    event = get_object_or_404(Event, id=event_id)

    if request.method == 'POST':

        form = EventForm(request.POST, instance=event)

        if form.is_valid():

            updated_event = form.save(commit=False)

            if updated_event.end_date <= updated_event.start_date:
                form.add_error(
                    'end_date',
                    'End date and time must be after the start date and time.'
                )

            else:
                updated_event.save()

                log_activity(
                    request.user,
                    'UPDATE',
                    f'Updated event: {updated_event.title}'
                )

                messages.success(
                    request,
                    'Event updated successfully!'
                )

                return redirect('event_list')

    else:
        form = EventForm(instance=event)

    return render(
        request,
        'events/edit_event.html',
        {
            'form': form,
            'event': event,
        }
    )


# DELETE EXISTING EVENT
@login_required
def delete_event(request, event_id):

    if not can_manage_events(request.user):
        messages.error(
            request,
            'You do not have permission to delete events.'
        )
        return redirect('event_list')

    event = get_object_or_404(Event, id=event_id)

    if request.method == 'POST':

        event_title = event.title

        event.delete()

        log_activity(
            request.user,
            'DELETE',
            f'Deleted event: {event_title}'
        )

        messages.success(
            request,
            'Event deleted successfully!'
        )

        return redirect('event_list')

    return render(
        request,
        'events/confirm_delete.html',
        {'event': event}
    )
