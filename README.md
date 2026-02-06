

# Project 1: Text Encryption Suite

# 🔐 Text Encryption Suite

A comprehensive CLI tool demonstrating modern cryptographic primitives. This project implements symmetric encryption, asymmetric encryption, and hashing to secure sensitive text data.

## 🚀 Features
- **Symmetric Encryption:** AES-256 (GCM Mode) with PBKDF2 key derivation and random salting.
- **Asymmetric Encryption:** RSA (2048-bit) for secure key pair generation and small message encryption.
- **Integrity Verification:** SHA-256 hashing to verify data integrity.
- **Key Management:** Secure saving/loading of `.pem` keys.

## 🛠️ Tech Stack
- **Language:** Python 3.x
- **Libraries:** `cryptography`, `argparse`

## 📦 Installation
```bash
pip install cryptography

```


# Project 2: Network Traffic Analyzer


# 📡 Network Packet Analyzer

A real-time network traffic sniffer with a modern GUI. It captures raw packets, parses TCP/UDP/ICMP headers, and provides a live dashboard for network diagnostics.

## 🚀 Features
- **Real-Time Sniffing:** Captures packets on the wire using Scapy.
- **Protocol Analysis:** Identifies Source IP, Destination IP, Protocol type, and Payload size.
- **Modern GUI:** Built with `customtkinter` for a dark-mode, responsive interface.
- **Threaded Architecture:** Keeps the UI responsive during high-traffic capture.

## 🛠️ Tech Stack
- **Language:** Python 3.x
- **Libraries:** `scapy`, `customtkinter`, `threading`
- **System:** Requires Npcap (Windows) or libpcap (Linux).

## 📦 Installation
```bash
pip install scapy customtkinter
# Note: Install Npcap on Windows from [https://npcap.com/](https://npcap.com/)

```

## 💻 Usage

Run as **Administrator/Root**:

```bash
python packet_analyzer.py

```

1. Click **Start Capture**.
2. Browse the web to populate the table.
3. Click **Stop** to end the session.

# Project 3: Graphical Password Authentication


# 🎨 Graphical Password System (PassPoints)

An alternative authentication system where users log in by clicking specific points on an image rather than typing a text password. This mimics "Picture Password" security.

## 🚀 Features
- **Visual Auth:** Users register by selecting 3 secret coordinate points on an image.
- **Tolerance Algorithm:** Uses Euclidean Distance to allow for natural human variance (clicks within 20px radius are accepted).
- **Secure Storage:** Stores coordinate sequences securely in SQLite (hashed/serialized).
- **Dual Mode:** Tabbed interface for Sign Up and Login.

## 🛠️ Tech Stack
- **Language:** Python 3.x
- **Libraries:** `customtkinter`, `Pillow`, `sqlite3`

## 📦 Installation
```bash
pip install customtkinter Pillow

```

# Project 4: Threat Intelligence Platform

# 🛡️ Threat Intelligence Platform (TIP)

A backend system that aggregates, normalizes, and stores real-time malware indicators (IOCs) from public feeds.

## 🚀 Features
- **Automated Ingestion:** Fetches live malware data from URLHaus (Abuse.ch).
- **ETL Pipeline:** Cleans CSV data, removes comments, and normalizes fields.
- **Deduplication:** Uses MongoDB `upsert` logic to prevent duplicate IOC entries.
- **Search API:** CLI interface to query the database for specific threat signatures (e.g., "exe", "win32").

## 🛠️ Tech Stack
- **Language:** Python 3.x
- **Database:** MongoDB (Local Instance)
- **Libraries:** `pymongo`, `pandas`, `requests`

## 📦 Installation
1. Ensure MongoDB Community Server is running.
2. Install Python dependencies:
```bash
pip install pymongo pandas requests

```

# Project 5: Cryptographic Key Management System

# 🔑 Key Management System (KMS)

A secure vault application demonstrating the principle of **Key Wrapping**. Keys are never stored in plaintext; they are encrypted by a Master Key (KEK) before storage.

## 🚀 Features
- **Key Wrapping:** Implements the KEK (Key Encryption Key) vs DEK (Data Encryption Key) architecture.
- **Key Rotation:** Automates the retirement of old keys and generation of new ones.
- **Audit Logging:** Tracks every key access attempt in a tamper-evident log file.
- **Persistent Storage:** SQLite database for encrypted key blobs.

## 🛠️ Tech Stack
- **Language:** Python 3.x
- **Libraries:** `cryptography`, `sqlite3`, `logging`

## 📦 Installation
```bash
pip install cryptography

```

# Project 6: IoT Security Scanner


# 📠 IoT Security Scanner

A network reconnaissance tool designed to identify and analyze IoT devices (cameras, smart plugs, thermostats) on a local network.

## 🚀 Features
- **Device Discovery:** Uses ARP broadcasting to map all active IP/MAC addresses.
- **Vendor Fingerprinting:** Queries OUI (Organizationally Unique Identifier) APIs to identify device manufacturers.
- **Vulnerability Scanning:** Checks specifically for open IoT ports (MQTT: 1883, RTSP: 554, Telnet: 23).
- **Interface Selection:** Auto-detects and allows selection of Wi-Fi/Ethernet adapters.

## 🛠️ Tech Stack
- **Language:** Python 3.x
- **Libraries:** `scapy`, `requests`

## 📦 Installation
```bash
pip install scapy requests

```

# Project 7: Ransomware Detection System


# 🦠 Ransomware Detection (Honeypot)

A behavioral analysis tool that detects ransomware activity by monitoring a "Honeypot" folder for suspicious file modifications.

## 🚀 Features
- **Honeypot Strategy:** Creates a decoy folder (`my_documents_honeypot`) filled with bait files.
- **Heuristic 1 (Extensions):** Detects files renamed to `.locked`, `.enc`, `.wcry`.
- **Heuristic 2 (Speed):** Detects mass-modification events (e.g., >5 files changed in <2 seconds).
- **Real-Time Alerting:** Uses OS-level file system hooks for instant detection.

## 🛠️ Tech Stack
- **Language:** Python 3.x
- **Libraries:** `watchdog`

## 📦 Installation
```bash
pip install watchdog

```

## 💻 Usage

1. Start the detector:

```bash
python ransomware_detector.py

```

2. (Optional) Run the attack simulator in a separate terminal to test:

```bash
python ransomware_sim.py

```


# Project 8: Blockchain Data Integrity System


# ⛓️ Blockchain Data Integrity Ledger

A custom-built local blockchain designed to ensure the immutability of system logs. It uses cryptographic linking to prevent data tampering.

## 🚀 Features
- **Immutable Ledger:** Each block contains the SHA-256 hash of the previous block. 
- **Tamper Detection:** Automatically detects if any historical record has been altered.
- **Proof of Work:** Implements a mining mechanism (Nonce/Difficulty) to simulate block validation.
- **Genesis Block:** Automated chain initialization.

## 🛠️ Tech Stack
- **Language:** Python 3.x (Standard Library only: `hashlib`, `json`, `time`)

## 📦 Installation
No external dependencies required.

## 💻 Usage
```bash
python blockchain_integrity.py

```

