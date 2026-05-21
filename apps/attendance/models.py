from django.db import models
import uuid
from django.conf import settings
from django.utils import timezone


class AttendanceSession(models.Model):

    "Represents a specific event (Class, Meeting ), shifts Instructors create the to start accepting scans from students. "
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='sessions')

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)

    # For geofencing, we can store the center point of the allowed area and a radius. When a student scans in, we can calculate the distance from this center point to determine if they are within the allowed area.
    latitude = models.DecimalField(
        max_digits=9, decimal_places=6, blank=True, null=True)
    longitude = models.DecimalField(
        max_digits=9, decimal_places=6, blank=True, null=True)
    radius_meters = models.PositiveIntegerField(
        default=100, help_text="Radius in meters for geofencing(Alloed distance from center in meters)")

    # start and end time of the session, after end time no more scans will be accepted
    start_time = models.DateTimeField(default=timezone.now)
    end_time = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField(
        null=True, blank=True, help_text="The time when the session expires and stops accepting scans. This can be used in conjunction with end_time or independently to control the session duration.")
    is_active = models.BooleanField(
        default=True, help_text="Indicates if the session is currently active and accepting scans.")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} by {self.created_by} ({self.id})"


class AttendanceRecord(models.Model):
    "high Status attendance record for a student in a specific session, this is created when a student scans the QR code for a session. It captures the location, time, and device information at the time of scan for geofencing validation and reporting purposes. The status field can be used to indicate if the attendance is valid, flagged for review, or marked as late/absent based on the scan data and session rules."
    "Represents a single attendance record for a student in a specific session."
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.ForeignKey(
        AttendanceSession, on_delete=models.CASCADE, related_name='records')
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='attendance_records')
    device_id = models.CharField(max_length=255, blank=True, null=True)
    ip_address = models.GenericIPAddressField(blank=True, null=True)

    # capturethe user location at the time of scan for geofencing validation
    captured_latitude = models.DecimalField(
        max_digits=9, decimal_places=6, blank=True, null=True)
    captured_longitude = models.DecimalField(
        max_digits=9, decimal_places=6, blank=True, null=True)

    # distance_from_sessio_center(meters) is calculated at the time of scan and stored for reporting purposes
    distance_from_center = models.FloatField(
        null=True, blank=True, help_text="Distance in meters from the session center at the time of scan.")

    # scanned with a specific device, we can use this for device based validations or reporting
    scanned_device_info = models.CharField(
        max_length=255, blank=True, null=True)
    scanned_at = models.DateTimeField(auto_now_add=True)

    STATUS_CHOICES = [
        ('present', 'Present'),
        ('absent', 'Absent'),
        ('late', 'Late'),
        ('excused', 'Excused'),
        ('flagged', 'Flagged for Review'),
    ]
    status = models.CharField(
        max_length=10, choices=STATUS_CHOICES, default='present')

    class Meta:
        # A user cannot scan into the same session multiple times, we can enforce this at the database level
        # Ensure one record per session per student
        unique_together = ('user', 'session')
        # order by decending order, newest scan first
        ordering = ['-scanned_at']
        indexes = [
            # For efficient querying of records by session and time
            models.Index(fields=['status', 'scanned_at']),
        ]

    def __str__(self):
        return f"AttendanceRecord for session {self.session.title} at {self.scanned_at} - Status: {self.status} - {self.user.email}"
