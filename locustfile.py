from locust import HttpUser, task, between


class AttendanceUser(HttpUser):
    wait_time = between(1, 5)

    @task
    def scan_qr(self):
        self.client.post("/api/v1/attendance/scan/", json={
            "qr_token": "simulated_token",
            "session_id": "uuid-here",
            "lat": 6.5, "lng": 3.3,
            "device_id": "test_device"
        })
