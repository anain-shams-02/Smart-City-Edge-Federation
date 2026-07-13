# src/config.py
import os

NODE_PORTS = {1: 5001, 2: 5002, 3: 5003, 4: 5004, 5: 5005}

# Detect if running in Docker
DOCKER_MODE = os.environ.get('DOCKER_ENV', 'false').lower() == 'true'

if DOCKER_MODE:
    # In Docker, use service names (e.g., node1, node2, ...)
    def get_base_url(node_id):
        return f"http://node{node_id}"
else:
    # Local testing
    BASE_URL = "http://localhost"
    def get_base_url(node_id):
        return BASE_URL

THRESHOLD = 3
TOTAL_SHARES = 5
API_TOKEN = "smartcity_secret_2026"

def get_neighbors(node_id):
    return [n for n in NODE_PORTS if n != node_id]