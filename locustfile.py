import random
import string
from locust import HttpUser, FastHttpUser, task, between

# Shared test data
SEED_PRODUCT_IDS = [1, 2, 3]


def random_sku():
    return "".join(random.choices(string.ascii_uppercase, k=3)) + "-" + \
           "".join(random.choices(string.digits, k=3)) + "-" + \
           "".join(random.choices(string.ascii_uppercase, k=3))


def random_product_body():
    return {
        "product_id": 0,  # server assigns the real ID
        "sku": random_sku(),
        "manufacturer": random.choice([
            "Acme Corp", "Globex Inc", "Initech", "Umbrella Co", "Wayne Enterprises"
        ]),
        "category_id": random.randint(1, 50),
        "weight": random.randint(100, 10000),
        "some_other_id": random.randint(1, 1000),
    }


def random_update_body():
    return {
        "product_id": 0,
        "sku": random_sku(),
        "manufacturer": "Updated Manufacturer",
        "category_id": random.randint(1, 50),
        "weight": random.randint(100, 10000),
        "some_other_id": random.randint(1, 1000),
    }


# ---------- HttpUser (standard) ----------

class ProductHttpUser(HttpUser):
    """Standard HttpUser for Product API load testing."""
    wait_time = between(1, 3)

    @task(5)
    def get_existing_product(self):
        """GET a product that exists (read-heavy workload)."""
        pid = random.choice(SEED_PRODUCT_IDS)
        self.client.get(f"/products/{pid}", name="/products/[id]")

    @task(2)
    def get_nonexistent_product(self):
        """GET a product that doesn't exist (expect 404)."""
        self.client.get("/products/99999", name="/products/[id] (404)")

    @task(2)
    def create_product(self):
        """POST to create a new product."""
        body = random_product_body()
        with self.client.post("/products", json=body, name="/products (create)",
                              catch_response=True) as resp:
            if resp.status_code == 201:
                data = resp.json()
                SEED_PRODUCT_IDS.append(data["product_id"])
                resp.success()

    @task(1)
    def update_product_details(self):
        """POST to update product details."""
        if not SEED_PRODUCT_IDS:
            return
        pid = random.choice(SEED_PRODUCT_IDS)
        body = random_update_body()
        self.client.post(f"/products/{pid}/details", json=body,
                         name="/products/[id]/details")


# ---------- FastHttpUser (gevent-based, higher throughput) ----------

class ProductFastHttpUser(FastHttpUser):
    """FastHttpUser for comparison — uses gevent-based HTTP client for higher throughput."""
    wait_time = between(1, 3)

    @task(5)
    def get_existing_product(self):
        pid = random.choice(SEED_PRODUCT_IDS)
        self.client.get(f"/products/{pid}", name="/products/[id] (fast)")

    @task(2)
    def get_nonexistent_product(self):
        self.client.get("/products/99999", name="/products/[id] (404, fast)")

    @task(2)
    def create_product(self):
        body = random_product_body()
        with self.client.post("/products", json=body, name="/products (create, fast)",
                              catch_response=True) as resp:
            if resp.status_code == 201:
                data = resp.json()
                SEED_PRODUCT_IDS.append(data["product_id"])
                resp.success()

    @task(1)
    def update_product_details(self):
        if not SEED_PRODUCT_IDS:
            return
        pid = random.choice(SEED_PRODUCT_IDS)
        body = random_update_body()
        self.client.post(f"/products/{pid}/details", json=body,
                         name="/products/[id]/details (fast)")
