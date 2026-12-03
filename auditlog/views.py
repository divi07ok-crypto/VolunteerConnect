
from django.shortcuts import render
from django.contrib.auth.decorators import login_required

from .models import AuditLog


@login_required
def audit_history(request):

    if not request.user.is_superuser:
        return render(
            request,
            'auditlog/audit_history.html',
            {
                'audit_logs': [],
                'access_denied': True
            }
        )

    audit_logs = AuditLog.objects.select_related(
        'user'
    ).all()

    return render(
        request,
        'auditlog/audit_history.html',
        {
            'audit_logs': audit_logs,
            'access_denied': False
        }
    )
