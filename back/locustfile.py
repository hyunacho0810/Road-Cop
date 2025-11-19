from locust import HttpUser, task, between
import json

class APIUser(HttpUser):
    wait_time = between(1, 5)  # Wait 1-5 seconds between tasks

    @task
    def test_auth_endpoint(self):
        # Example task simulating an authentication request
        payload = {
            "stationCode": "RC-1810357-61333",
            "password": ""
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
        headers = {'Authorization': 'Bearer '}

        with self.client.get("/api/v1/dashboard", headers=headers, catch_response=True) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Failed to access dashboard: {response.text}")