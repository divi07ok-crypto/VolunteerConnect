
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q, F

from events.models import Event
from shifts.models import Shift, Signup


def login_view(request):

    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect('dashboard')

        return render(request, 'accounts/login.html', {
            'error': 'Invalid username or password!'
        })

    return render(request, 'accounts/login.html')


@login_required
def dashboard_view(request):

    # Total events in the database
    total_events = Event.objects.count()

    # Count shifts that still have available vacancies
    available_shifts = Shift.objects.annotate(
        registered_count=Count(
            'signups',
            filter=Q(signups__status='REGISTERED')
        )
    ).filter(
        registered_count__lt=F('capacity')
    ).count()

    # Logged-in user's active registrations
    my_signups = Signup.objects.filter(
        volunteer=request.user,
        status='REGISTERED'
    ).count()

    context = {
        'total_events': total_events,
        'available_shifts': available_shifts,
        'my_signups': my_signups,
    }

    return render(
        request,
        'accounts/dashboard.html',
        context
    )


def logout_view(request):

    if request.method == 'POST':
        logout(request)

    return redirect('login')
