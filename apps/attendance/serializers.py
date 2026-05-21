from rest_framework import serializers

from .models import AttendanceSession, AttendanceRecord
from apps.users.serializers import UserSerializer
from drf_spectacular.utils import extend_schema_field


class AttendanceScanSerializer(serializers.Serializer):
    """
    Validates incoming attendance scan payload.
    """

    session_id = serializers.UUIDField()

    qr_token = serializers.CharField()

    lat = serializers.DecimalField(
        max_digits=9,
        decimal_places=6
    )

    lng = serializers.DecimalField(
        max_digits=9,
        decimal_places=6
    )

    device_id = serializers.CharField(
        max_length=255
    )

    def validate_session_id(self, value):

        if not AttendanceSession.objects.filter(
            id=value,
            is_active=True
        ).exists():

            raise serializers.ValidationError(
                "This attendance session is not active."
            )

        return value


class AttendanceSessionSerializer(serializers.ModelSerializer):
    """
    Serializer for attendance sessions.
    """

    qr_token = serializers.SerializerMethodField()

    class Meta:

        model = AttendanceSession

        fields = [
            'id',
            'title',
            'description',
            'latitude',
            'longitude',
            'radius_meters',
            'is_active',
            'start_time',
            'qr_token',
        ]

        read_only_fields = [
            'id',
            'created_by',
            'qr_token',
        ]

    @extend_schema_field(serializers.CharField())
    def get_qr_token(self, obj):

        from .services.qr_service import QRService

        return QRService.generate_session_token(
            str(obj.id)
        )


class AttendanceRecordSerializer(serializers.ModelSerializer):
    """
    Basic attendance record serializer.
    """

    user = UserSerializer(read_only=True)

    class Meta:

        model = AttendanceRecord

        fields = [
            'id',
            'user',
            'session',
            'status',
            'scanned_at',
            'captured_latitude',
            'captured_longitude',
            'distance_from_center',
            'device_id',
            'ip_address',
        ]

        read_only_fields = [
            'id',
            'scanned_at',
            'distance_from_center',
            'ip_address',
        ]


class AttendanceSessionListSerializer(
    serializers.ModelSerializer
):
    """
    Lightweight session list serializer.
    """

    class Meta:

        model = AttendanceSession

        fields = [
            'id',
            'title',
            'description',
            'start_time',
            'is_active',
        ]

        read_only_fields = [
            'id',
            'created_by',
        ]


class AttendanceSessionDetailSerializer(
    serializers.ModelSerializer
):
    """
    Detailed session serializer.
    """

    class Meta:

        model = AttendanceSession

        fields = [
            'id',
            'title',
            'description',
            'latitude',
            'longitude',
            'radius_meters',
            'start_time',
            'expires_at',
            'is_active',
        ]

        read_only_fields = [
            'id',
            'created_by',
        ]


class AttendanceRecordDetailSerializer(
    serializers.ModelSerializer
):
    """
    Detailed attendance record serializer.
    """

    user = UserSerializer(read_only=True)

    class Meta:

        model = AttendanceRecord

        fields = [
            'id',
            'user',
            'session',
            'status',
            'scanned_at',
            'captured_latitude',
            'captured_longitude',
            'distance_from_center',
            'device_id',
            'ip_address',
        ]

        read_only_fields = [
            'id',
            'scanned_at',
        ]


class AttendanceSessionCreateSerializer(
    serializers.ModelSerializer
):
    """
    Create session serializer.
    """

    class Meta:

        model = AttendanceSession

        fields = [
            'title',
            'description',
            'latitude',
            'longitude',
            'radius_meters',
            'start_time',
            'expires_at',
        ]


class AttendanceSessionUpdateSerializer(
    serializers.ModelSerializer
):
    """
    Update session serializer.
    """

    class Meta:

        model = AttendanceSession

        fields = [
            'title',
            'description',
            'latitude',
            'longitude',
            'radius_meters',
            'start_time',
            'expires_at',
            'is_active',
        ]


class AttendanceAnaylysisSerializers(
    serializers.ModelSerializer
):
    """
    Analytics serializer.
    """

    user = UserSerializer(read_only=True)

    class Meta:

        model = AttendanceRecord

        fields = [
            'id',
            'user',
            'session',
            'status',
            'scanned_at',
            'captured_latitude',
            'captured_longitude',
            'distance_from_center',
            'device_id',
            'ip_address',
        ]
