from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):

    ROLE_CHOICES = (
        ("doctor", "doctor"),
        ("patient", "patient"),
    )

    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES
    )

    is_approved = models.BooleanField(default=False)

    phone = models.CharField(
        max_length=10,
        unique=True
    )

    google_refresh_token = models.TextField(
        blank=True,
        null=True
    )

    google_calendar_email = models.EmailField(
        blank=True,
        null=True
    )

    def __str__(self):
        return self.username


class Doctor(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )

    specialization = models.CharField(max_length=100)

    license_number = models.CharField(max_length=100)

    hospital = models.CharField(max_length=150)

    experience = models.PositiveIntegerField()

    def __str__(self):
        return self.user.username


class Patient(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )

    age = models.PositiveIntegerField()

    gender = models.CharField(
        max_length=10
    )

    blood_group = models.CharField(
        max_length=5,
        blank=True,
        null=True
    )

    address = models.TextField(
        blank=True,
        null=True
    )

    def __str__(self):
        return self.user.username


class Availability(models.Model):

    doctor = models.ForeignKey(
        Doctor,
        on_delete=models.CASCADE,
        related_name="availability"
    )

    date = models.DateField()

    start_time = models.TimeField()

    end_time = models.TimeField()

    is_booked = models.BooleanField(default=False)

    # Google Calendar Event ID
    google_event_id = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.doctor.user.username} - {self.date}"


class Appointment(models.Model):

    doctor = models.ForeignKey(
        Doctor,
        on_delete=models.CASCADE
    )

    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE
    )

    slot = models.OneToOneField(
        Availability,
        on_delete=models.CASCADE
    )

    STATUS_CHOICES = (
        ("Upcoming", "Upcoming"),
        ("Completed", "Completed"),
        ("Cancelled", "Cancelled"),
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="Upcoming"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.patient.user.username} -> {self.doctor.user.username}"