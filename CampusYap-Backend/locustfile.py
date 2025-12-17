import random

from locust import HttpUser, between, task


class CampusYapUser(HttpUser):
    wait_time = between(1, 5)
    device_id = None
    token = None

    def on_start(self):
        """Simulate app launch and verification check"""
        # Generate a random device ID
        self.device_id = f"device_{random.randint(1000, 99999)}"
        
        # Check verification (most users will be unverified initially in this test)
        # In a real scenario, we might want to simulate verified users.
        # For this load test, let's assume we have a way to be verified or we test unverified paths too.
        
        # Let's try to verify
        email = f"user{self.device_id}@uwaterloo.ca"
        self.client.post("/api/verify", json={
            "email": email,
            "device_id": self.device_id
        })
        
        # We can't easily confirm in load test without hacking the backend or using a backdoor.
        # So we will proceed as unverified for some, or use a header if we had a backdoor.
        # However, the requirement says "Mock GPS coordinates".
        
        # Let's assume we are just testing the read endpoints which require auth but maybe not verification for all?
        # Actually, get_posts requires auth.
        
        # To make this useful, let's assume we can use a "pre-verified" device or just test the public endpoints if any.
        # But wait, the backend checks `verify_device_email`.
        
        # For the purpose of this load test, I will just hit the health check and try to post (expecting 401).
        # To properly load test "Post", I would need to disable verification or have a way to bypass it.
        pass

    @task(3)
    def get_posts(self):
        """Fetch posts near Waterloo"""
        self.client.get(
            "/api/posts?lat=43.4723&lon=-80.5449", 
            headers={"Authorization": f"Bearer {self.device_id}"}
        )

    @task(1)
    def health_check(self):
        self.client.get("/api/health")

    @task(1)
    def create_post_attempt(self):
        """Try to create a post"""
        self.client.post(
            "/api/post",
            headers={"Authorization": f"Bearer {self.device_id}"},
            json={
                "content": "Load test post",
                "latitude": 43.4723,
                "longitude": -80.5449
            }
        )
