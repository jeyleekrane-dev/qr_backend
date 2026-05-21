from django.contrib import admin
from .models import AttendanceRecord, AttendanceSession
from django.utils.translation import gettext_lazy as _


@admin.register(AttendanceRecord)
class AttendanceRecordAdmin (admin.ModelAdmin):
    list_display = ('session', 'user', 'device_id',
                    'ip_address', 'captured_latitude', 'captured_longitude')
    search_fields = ('session__title', 'user__email', 'device_id')
    list_filter = ('session__title', 'user__email')


@admin.register(AttendanceSession)
class AttendaceSessionAdmin(admin.ModelAdmin):
    list_display = ('title', 'created_by', 'is_active', 'created_at')
    search_fields = ('title', 'created_by')
    list_filter = ('is_active', 'created_at')
