
from django.db import models
from django.contrib.auth.models import User
from events.models import Event


class Shift(models.Model):
    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name='shifts'
    )

    title = models.CharField(max_length=150)
    description = models.TextField(blank=True)

    start_time = models.DateTimeField()
    end_time = models.DateTimeField()

    capacity = models.PositiveIntegerField(default=10)

    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - {self.event.title}"

    @property
    def signup_count(self):
        return self.signups.count()

    @property
    def available_slots(self):
        return max(0, self.capacity - self.signup_count)


class Signup(models.Model):

    STATUS_CHOICES = [
        ('REGISTERED', 'Registered'),
        ('CANCELLED', 'Cancelled'),
    ]

    volunteer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='shift_signups'
    )

    shift = models.ForeignKey(
        Shift,
        on_delete=models.CASCADE,
        related_name='signups'
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='REGISTERED'
    )

    signed_up_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['volunteer', 'shift'],
                name='unique_volunteer_shift_signup'
            )
        ]

    def __str__(self):
        return f"{self.volunteer.username} - {self.shift.title}"
