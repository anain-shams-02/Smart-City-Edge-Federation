# src/node.py
import sys
import time
import threading
import requests
from flask import Flask, request, jsonify

from shamir import split_secret, reconstruct_secret
from crypto_utils import generate_aes_key
from config import NODE_PORTS, THRESHOLD, TOTAL_SHARES, API_TOKEN, get_neighbors, get_base_url

app = Flask(__name__)

class EdgeNode:
    def __init__(self, node_id):
        self.node_id = node_id
        self.port = NODE_PORTS[node_id]
        self.share_store = {}
        self.master_key = None
        self.is_master = (node_id == 1)

    def initialize_filesystem(self):
        if not self.is_master:
            return
        master_key = generate_aes_key()
        self.master_key = master_key
        print(f"[Node {self.node_id}] Master key: {master_key.hex()}")
        shares = split_secret(master_key, THRESHOLD, TOTAL_SHARES)
        for idx, val in shares:
            self.share_store[f"share_{idx}"] = val
        print(f"[Node {self.node_id}] Stored {len(shares)} shares.")

    def fetch_my_share(self):
        if self.is_master:
            return
        for attempt in range(5):
            try:
                url = f"{get_base_url(1)}:{NODE_PORTS[1]}/get_share"
                params = {"share_index": self.node_id}
                headers = {"X-API-Key": API_TOKEN}
                resp = requests.get(url, params=params, headers=headers, timeout=2)
                if resp.status_code == 200:
                    val = resp.json().get("share_value")
                    if val is not None:
                        self.share_store[f"share_{self.node_id}"] = val
                        print(f"[Node {self.node_id}] Received my share from master.")
                        return
                elif resp.status_code == 404:
                    print(f"[Node {self.node_id}] Master doesn't have my share yet, retry...")
                time.sleep(0.5)
            except Exception as e:
                print(f"[Node {self.node_id}] Could not fetch my share: {e}")
                time.sleep(0.5)
        print(f"[Node {self.node_id}] Failed to get my share after retries.")

    def collect_shares(self):
        print(f"[Node {self.node_id}] Collecting shares...")
        collected = []
        for neighbour in get_neighbors(self.node_id):
            # Wait for neighbour to be ready
            ready = False
            for attempt in range(5):
                try:
                    ping_url = f"{get_base_url(neighbour)}:{NODE_PORTS[neighbour]}/ping"
                    resp = requests.get(ping_url, timeout=1)
                    if resp.status_code == 200:
                        ready = True
                        break
                except:
                    pass
                time.sleep(0.5)
            if not ready:
                print(f"[Node {self.node_id}] Neighbour {neighbour} not ready, skipping.")
                continue
            # Now get the share with retries
            for attempt in range(3):
                try:
                    share_url = f"{get_base_url(neighbour)}:{NODE_PORTS[neighbour]}/get_share"
                    params = {"share_index": neighbour}
                    headers = {"X-API-Key": API_TOKEN}
                    resp = requests.get(share_url, params=params, headers=headers, timeout=2)
                    if resp.status_code == 200:
                        val = resp.json().get("share_value")
                        if val is not None:
                            collected.append((neighbour, val))
                            print(f"[Node {self.node_id}] Got share {neighbour} from Node {neighbour}")
                            break
                    elif resp.status_code == 404:
                        time.sleep(0.5)
                        continue
                    else:
                        break
                except Exception:
                    time.sleep(0.5)
                    continue
            if len(collected) >= THRESHOLD:
                break

        if len(collected) >= THRESHOLD:
            self.master_key = reconstruct_secret(collected, secret_length=16)
            print(f"[Node {self.node_id}] SUCCESS: Key = {self.master_key.hex()}")
            self.mount_filesystem()
        else:
            print(f"[Node {self.node_id}] FAIL: Only {len(collected)} shares (need {THRESHOLD})")

    def mount_filesystem(self):
        print(f"[Node {self.node_id}] 🔓 Partition mounted!")

    def boot(self):
        if self.is_master:
            self.initialize_filesystem()
            self.mount_filesystem()
            print(f"[Node {self.node_id}] Master ready.")
        else:
            self.fetch_my_share()
            time.sleep(2)
            self.collect_shares()

# ---------- Flask Routes ----------
@app.route('/ping', methods=['GET'])
def ping():
    return jsonify({"status": "ready"})

@app.route('/get_share', methods=['GET'])
def get_share():
    if request.headers.get('X-API-Key') != API_TOKEN:
        return jsonify({"error": "Unauthorized"}), 401
    share_index = request.args.get('share_index', type=int)
    if share_index is None:
        return jsonify({"error": "Missing share_index"}), 400
    key = f"share_{share_index}"
    if key in node.share_store:
        return jsonify({"share_value": node.share_store[key]})
    else:
        return jsonify({"error": "Share not found"}), 404

@app.route('/receive_share', methods=['POST'])
def receive_share():
    if request.headers.get('X-API-Key') != API_TOKEN:
        return jsonify({"error": "Unauthorized"}), 401
    data = request.get_json()
    idx = data.get('share_index')
    val = data.get('share_value')
    if idx is None or val is None:
        return jsonify({"error": "Missing fields"}), 400
    node.share_store[f"share_{idx}"] = val
    return jsonify({"status": "ok"})

# ---------- Run ----------
node = None

if __name__ == "__main__":
    node_id = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    node = EdgeNode(node_id)
    def start_flask():
        app.run(host='0.0.0.0', port=node.port, debug=False, use_reloader=False)
    threading.Thread(target=start_flask, daemon=True).start()
    time.sleep(1)
    node.boot()
    while True:
        time.sleep(1)