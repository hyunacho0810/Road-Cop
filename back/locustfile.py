from locust import HttpUser, task, between
import json

class APIUser(HttpUser):
    wait_time = between(1, 5)  # Wait 1-5 seconds between tasks

    @task
    def test_auth_endpoint(self):
        # Example task simulating an authentication request
        payload = {
            "stationCode": "RC-1339198-96935",
            "password": "RC-1339198-96935"
        }
        headers = {'Content-Type': 'application/json'}

        with self.client.post("/api/v1/auth/login", json=payload, headers=headers, catch_response=True) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Failed to login: {response.text}")

    @task
    def test_dashboard_endpoint(self):
        # Example task for testing dashboard access
        headers = {'Authorization': 'Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJSQy0xMzM5MTk4LTk2OTM1Iiwic3RhdGlvbl9pZCI6MjQ1LCJzdGF0aW9uX25hbWUiOiJcdWM5YzRcdWM4ZmMgXHVhY2JkXHVjYzMwXHVjMTFjIiwiZXhwIjoxNzY0MTI0NTQ3LCJ0eXBlIjoiYWNjZXNzIn0.eYWqi6AN298OTbBiMa-6AOMxm4nWyDWmXSEnUPVMfRY'}

        with self.client.get("/api/v1/dashboard", headers=headers, catch_response=True) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Failed to access dashboard: {response.text}")

    @task
    def test_qr_endpoint(self):
        # Example task for testing dashboard access
        headers = {'X-QR-Token': '7d7986'}

        with self.client.get("/api/v1/notices/99/qr", headers=headers, catch_response=True) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Failed to access dashboard: {response.text}")

    @task
    def test_qr_endpoint(self):
        # Example task for testing dashboard access
        headers = {'X-QR-Token': '7d7986'}

        with self.client.get("/api/v1/notices/99/qr", headers=headers, catch_response=True) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Failed to access dashboard: {response.text}")