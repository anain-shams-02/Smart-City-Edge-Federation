🏙️ Federated Edge File System for Smart Cities
A secure, distributed file system for edge devices in Smart City environments.
Devices must join a federation and collect cryptographic key shares from neighbours to mount encrypted storage.

https://img.shields.io/badge/Python-3.9+-blue.svg
https://img.shields.io/badge/Docker-%E2%9C%94-blue
https://img.shields.io/badge/License-MIT-green.svg

📌 Overview
In a Smart City, edge devices (Raspberry Pi / MPU) need to store sensitive data securely. This project ensures that a device's encrypted partition is not accessible immediately after boot. Instead, the device must:

Join a federation of trusted edge nodes.

Request cryptographic key shares from its neighbours.

Reconstruct the master AES‑128 key (using Shamir Secret Sharing – 3‑of‑5 threshold).

Mount the secure partition and continue operation.

This eliminates single points of failure and makes the system resilient even if some nodes are offline or compromised.

✨ Key Features
Feature	Description
AES‑128 Encryption	Symmetric key for file system confidentiality.
Shamir Secret Sharing (3‑of‑5)	Split master key into 5 shares; any 3 can reconstruct.
Node Federation	Nodes discover and authenticate each other.
REST API (Flask)	Secure share exchange over HTTP with API token.
Retry Logic & Health Checks	Handles temporary unavailability of neighbours.
Docker‑Compose	Simulate a 5‑node Smart City edge network.
Portable	Works on any platform with Python or Docker (including ARM/Raspberry Pi).
🏗️ Architecture
text
          ┌──────────────────────────────────────────────┐
          │               Smart City Network              │
          │  (Docker bridge network or physical network)  │
          └──────────────────────────────────────────────┘
                    ▲         ▲         ▲
                    │         │         │
         ┌──────────┴───┐ ┌───┴──────────┐ ┌──────────┴───┐
         │   Edge Node 1 │ │   Edge Node 2 │ │   Edge Node 3 │
         │   (Master)    │ │   (Worker)    │ │   (Worker)    │
         │  Port 5001    │ │  Port 5002    │ │  Port 5003    │
         └───────────────┘ └──────────────┘ └──────────────┘
              │                                  │
              ├─────────────┬────────────────────┤
              │             │                    │
         ┌────┴────┐   ┌────┴────┐         ┌────┴────┐
         │Node 4   │   │Node 5   │         │ ...     │
         │Port 5004│   │Port 5005│         │         │
         └─────────┘   └─────────┘         └─────────┘
Boot Sequence:

Master (Node 1) generates the master AES‑128 key.

Master splits the key into 5 shares using Shamir.

Master sends each share to the corresponding node (share n → Node n).

Each worker node requests its own share from the master.

Each node then requests shares from 3 neighbours (including itself).

With ≥3 shares, the node reconstructs the master key.

All nodes mount the encrypted partition.

🛠️ Technologies
Python 3.9+ – Core logic.

Flask – REST API for share exchange.

Requests – HTTP client for inter‑node communication.

PyCryptodome – Shamir Secret Sharing and AES‑128 encryption.

Docker & Docker‑Compose – Containerized deployment and orchestration.

🚀 Getting Started
Prerequisites
Python 3.9+ (for local run) or Docker & Docker‑Compose (for containerized run).

Git (to clone the repo).

Clone the Repository
bash
git clone https://github.com/your-username/federated-edge-fs.git
cd federated-edge-fs
🐍 Run Locally (Without Docker)
Open 5 terminals (one per node) and run:

bash
# Terminal 1 (Node 1 – Master)
python src/node.py 1

# Terminal 2 (Node 2)
python src/node.py 2

# Terminal 3 (Node 3)
python src/node.py 3

# Terminal 4 (Node 4)
python src/node.py 4

# Terminal 5 (Node 5)
python src/node.py 5
Expected output for all nodes:

text
[Node X] Received my share from master.
[Node X] Collecting shares...
[Node X] Got share 1 from Node 1
[Node X] Got share 2 from Node 2
[Node X] Got share 3 from Node 3
[Node X] SUCCESS: Key = 890b6b1d52903ccae1fb823cf1fa75be
[Node X] 🔓 Partition mounted!
🐳 Run with Docker Compose
From the project root:

bash
# Build the images
docker-compose build

# Start all 5 containers
docker-compose up
All nodes will start in the correct order, and you'll see the same SUCCESS messages.

🔐 Security Considerations
Threat	Mitigation
Key interception	API token authentication; future: TLS.
Node impersonation	API token; future: x.509 certificates.
Single point of failure	3‑of‑5 threshold – system survives if up to 2 nodes fail.
Replay attacks	Not currently implemented; future: nonces/timestamps.
Unauthorised mounting	Only nodes with 3 shares can mount.
📈 Future Improvements
TLS/HTTPS – Encrypt all inter‑node traffic.

Mutual TLS – Node identity via certificates instead of shared token.

Audit Logging – Log every share request and response.

Persistent Storage – Use Docker volumes to keep keys across restarts.

Automatic Node Discovery – Replace static neighbour list with mDNS or a discovery service.

Deploy on Raspberry Pi – This already runs on ARM; just use the Docker image.

📄 License
This project is licensed under the MIT License – see the LICENSE file for details.

🙏 Acknowledgements
Built as part of a System Security course, based on the concepts from Security in Computing (5th Edition) by Pfleeger, Pfleeger, and Margulies.