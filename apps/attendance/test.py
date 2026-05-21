import pytest
from django.urls import reverse
from rest_framework import status
from apps.attendance.services.qr_service import QRService


@pytest.mark.django_db
class TestAttendanceSecurity:
    def test_prevent_duplicate_scans(self, authenticated_client, session_data):
        """Ensures the unique_together constraint works under pressure."""
        url = reverse('attendance_scan')
        token = QRService.generate_session_token(session_data.id)

        payload = {
            "qr_token": token,
            "session_id": str(session_data.id),
            "lat": 6.5244, "lng": 3.3792,
            "device_id": "phone_abc_123"
        }

        # First scan - Success
        response1 = authenticated_client.post(url, payload)
        assert response1.status_code == status.HTTP_201_CREATED

        # Second scan - Must fail
        response2 = authenticated_client.post(url, payload)
        assert response2.status_code == status.HTTP_400_BAD_REQUEST
        assert response2.data['error'] == "You have already scanned for this session."

    def test_qr_token_validation(self, authenticated_client, session_data):
        """Ensures that invalid QR tokens are rejected."""
        url = reverse('attendance_scan')

        payload = {
            "qr_token": "invalid_token",
            "session_id": str(session_data.id),
            "lat": 6.5244, "lng": 3.3792,
            "device_id": "phone_abc_123"
        }

        response = authenticated_client.post(url, payload)
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data['error'] == "This attendance session ID is not active."

    def test_geofencing_validation(self, authenticated_client, session_data):
        """Ensures that scans outside the geofence are flagged."""
        url = reverse('attendance_scan')
        token = QRService.generate_session_token(session_data.id)

        payload = {
            "qr_token": token,
            "session_id": str(session_data.id),
            "lat": 0.0000, "lng": 0.0000,  # Far from session location
            "device_id": "phone_abc_123"
        }

        response = authenticated_client.post(url, payload)
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['attendance_status'] == 'flagged'
        assert response.data['within_geofence'] is False

    def test_valid_scan(self, authenticated_client, session_data):
        """Ensures that valid scans are recorded successfully."""
        url = reverse('attendance_scan')
        token = QRService.generate_session_token(session_data.id)

        payload = {
            "qr_token": token,
            "session_id": str(session_data.id),
            "lat": session_data.latitude,  # Within geofence
            "lng": session_data.longitude,
            "device_id": "phone_abc_123"
        }

        response = authenticated_client.post(url, payload)
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['attendance_status'] == 'present'
        assert response.data['within_geofence'] is True
