
from django.db import models
from django.contrib.auth.models import User
from shifts.models import Signup


class Attendance(models.Model):

    STATUS_CHOICES = [
        ('PRESENT', 'Present'),
        ('ABSENT', 'Absent'),
    ]

    signup = models.OneToOneField(
        Signup,
        on_delete=models.CASCADE,
        related_name='attendance'
    )

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='PRESENT'
    )

    remarks = models.TextField(
        blank=True
    )

    marked_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='marked_attendance'
    )

    marked_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        ordering = ['-marked_at']

    def __str__(self):
        return (
            f"{self.signup.volunteer.username} - "
            f"{self.signup.shift.title} - {self.status}"
        )
