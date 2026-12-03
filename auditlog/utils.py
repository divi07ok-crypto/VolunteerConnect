
from .models import AuditLog


def log_activity(user, action, description):
    AuditLog.objects.create(
        user=user if user and user.is_authenticated else None,
        action=action,
        description=description
    )
