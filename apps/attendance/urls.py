
from .views import AttendanceScanView
from django.urls import path
from .views import SessionCreateListView, RefreshQRView, AttendanceScanView, AttendanceAnalysisView


from apps.attendance.views import (
    AttendanceScanView,
    SessionCreateListView,
    RefreshQRView
)

urlpatterns = [

    # ... auth urls ...

    # Teacher Operations
    path('attendance/sessions/',
         SessionCreateListView.as_view(), name='session_create_list'),
    path('attendance/sessions/<uuid:session_id>/refresh-qr/',
         RefreshQRView.as_view(), name='refresh_qr'),

    # Student Operations
    path('attendance/scan/',
         AttendanceScanView.as_view(), name='attendance_scan'),
    path('attendance/sessions/<uuid:session_id>/analysis/',
         AttendanceAnalysisView.as_view(), name='attendance_analysis'),

]
