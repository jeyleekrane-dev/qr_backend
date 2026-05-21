from datetime import timedelta

from django.db import transaction, IntegrityError
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404
from django.utils import timezone

from rest_framework import generics, permissions, serializers, status
from rest_framework.response import Response
from rest_framework.throttling import UserRateThrottle
from rest_framework.views import APIView

from drf_spectacular.utils import extend_schema

from .models import AttendanceSession, AttendanceRecord
from .serializers import (
    AttendanceScanSerializer,
    AttendanceSessionSerializer,
    AttendanceRecordSerializer,
    AttendanceAnaylysisSerializers,
)
from .services.geo_service import GeoService
from .services.qr_service import QRService


class EmptySerializer(serializers.Serializer):
    pass


class ScanRateThrottle(UserRateThrottle):
    scope = 'scan'


class SessionCreateListView(generics.ListCreateAPIView):
    """
    Teachers can create and list their own sessions.
    """

    serializer_class = AttendanceSessionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):

        return AttendanceSession.objects.filter(
            created_by=self.request.user
        )

    def perform_create(self, serializer):

        serializer.save(created_by=self.request.user)


class RefreshQRView(APIView):
    """
    Lightweight endpoint to refresh a dynamic QR token.
    """

    permission_classes = [permissions.IsAuthenticated]
    serializer_class = EmptySerializer

    @extend_schema(
        request=None,
        responses={200: dict}
    )
    def get(self, request, session_id):

        try:

            session = AttendanceSession.objects.get(
                id=session_id,
                created_by=request.user
            )

            new_token = QRService.generate_session_token(
                str(session.id)
            )

            return Response({
                "qr_token": new_token
            })

        except AttendanceSession.DoesNotExist:

            return Response(
                {"error": "Session not found"},
                status=status.HTTP_404_NOT_FOUND
            )


class AttendanceScanView(APIView):
    """
    Handles student attendance scans.
    """

    permission_classes = [permissions.IsAuthenticated]
    throttle_classes = [ScanRateThrottle]
    serializer_class = AttendanceScanSerializer

    @extend_schema(
        request=AttendanceScanSerializer,
        responses={201: dict}
    )
    def post(self, request):

        serializer = AttendanceScanSerializer(
            data=request.data
        )

        if not serializer.is_valid():

            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        data = serializer.validated_data
        user = request.user

        session = get_object_or_404(
            AttendanceSession,
            id=data['session_id']
        )

        # Check if session is active
        if not session.is_active:

            return Response(
                {
                    "error": "This attendance session is no longer active."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # Check expiration
        if (
            session.expires_at and
            session.expires_at < timezone.now()
        ):

            return Response(
                {
                    "error": "This attendance session has expired."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # Anti-spam scan protection
        recent_scan = AttendanceRecord.objects.filter(
            user=user,
            scanned_at__gte=timezone.now() - timedelta(seconds=10)
        ).exists()

        if recent_scan:

            return Response(
                {
                    "error": (
                        "Please wait a few seconds before scanning again."
                    )
                },
                status=status.HTTP_429_TOO_MANY_REQUESTS
            )

        # Device binding verification
        if (
            user.device_id and
            user.device_id != data['device_id']
        ):

            return Response(
                {
                    "error": (
                        "This account is linked to another device."
                    )
                },
                status=status.HTTP_403_FORBIDDEN
            )

        # Bind first device automatically
        if not user.device_id:

            user.device_id = data['device_id']
            user.save(update_fields=['device_id'])

        # Validate QR token
        is_qr_valid, message = QRService.verify_session_token(
            token=data['qr_token'],
            session_id=str(session.id)
        )

        if not is_qr_valid:

            return Response(
                {"error": message},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Geofencing validation
        user_coords = (
            data['lat'],
            data['lng']
        )

        session_coords = (
            session.latitude,
            session.longitude
        )

        in_range, distance = GeoService.is_within_range(
            user_coords=user_coords,
            session_coords=session_coords,
            allowed_radius=session.radius_meters
        )

        try:

            with transaction.atomic():

                attendance_record = AttendanceRecord.objects.create(
                    user=user,
                    session=session,
                    captured_latitude=data['lat'],
                    captured_longitude=data['lng'],
                    distance_from_center=round(distance, 2),
                    device_id=data['device_id'],
                    ip_address=self.get_client_ip(request),
                    status='present' if in_range else 'flagged'
                )

            return Response(
                {
                    "message": "Attendance recorded successfully.",
                    "attendance_status": attendance_record.status,
                    "distance": f"{round(distance, 2)} meters",
                    "within_geofence": in_range
                },
                status=status.HTTP_201_CREATED
            )

        except IntegrityError:

            return Response(
                {
                    "error": (
                        "You have already scanned for this session."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST
            )

    def get_client_ip(self, request):

        x_forwarded_for = request.META.get(
            'HTTP_X_FORWARDED_FOR'
        )

        if x_forwarded_for:

            ip = x_forwarded_for.split(',')[0]

        else:

            ip = request.META.get('REMOTE_ADDR')

        return ip


class SessionLiveAnalyticsView(APIView):
    """
    Real-time analytics for a session.
    """

    permission_classes = [permissions.IsAuthenticated]
    serializer_class = AttendanceAnaylysisSerializers

    @extend_schema(
        responses=AttendanceAnaylysisSerializers(many=True)
    )
    def get(self, request, session_id):

        try:

            session = AttendanceSession.objects.get(
                id=session_id,
                created_by=request.user
            )

        except AttendanceSession.DoesNotExist:

            return Response(
                {"error": "Session not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        records = AttendanceRecord.objects.filter(
            session=session
        ).select_related('user')

        stats = records.aggregate(
            total_present=Count(
                'id',
                filter=Q(status='present')
            ),
            total_flagged=Count(
                'id',
                filter=Q(status='flagged')
            ),
        )

        serializer = AttendanceAnaylysisSerializers(
            records,
            many=True
        )

        return Response({
            "session_title": session.title,
            "stats": stats,
            "attendees": serializer.data
        })


class AttendanceAnalysisView(APIView):
    """
    Full attendance analysis endpoint.
    """

    permission_classes = [permissions.IsAuthenticated]
    serializer_class = AttendanceAnaylysisSerializers

    @extend_schema(
        responses=AttendanceAnaylysisSerializers(many=True)
    )
    def get(self, request, session_id):

        try:

            session = AttendanceSession.objects.get(
                id=session_id,
                created_by=request.user
            )

        except AttendanceSession.DoesNotExist:

            return Response(
                {"error": "Session not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        records = AttendanceRecord.objects.filter(
            session=session
        ).select_related('user')

        serializer = AttendanceAnaylysisSerializers(
            records,
            many=True
        )

        return Response({
            "session_title": session.title,
            "attendees": serializer.data
        })
