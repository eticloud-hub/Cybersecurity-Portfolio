import os
import sys
import sqlite3
import logging
import base64
import argparse
from datetime import datetime
from cryptography.fernet import Fernet

# --- Configuration ---
DB_NAME = "kms.db"
MASTER_KEY_FILE = "master.key"
AUDIT_LOG_FILE = "audit.log"

# --- Logging Setup ---
logging.basicConfig(
    filename=AUDIT_LOG_FILE,
    level=logging.INFO,
    format='[%(levelname)s] %(message)s'
)
console = logging.StreamHandler()
console.setLevel(logging.WARNING) # Print warnings/errors to console
logging.getLogger('').addHandler(console)

class KMSVault:
    def __init__(self):
        self.master_key = None
        self._load_or_generate_master_key()
        self._init_db()

    def _load_or_generate_master_key(self):
        """Checks for master.key, loads it, or generates a new one."""
        if os.path.exists(MASTER_KEY_FILE):
            with open(MASTER_KEY_FILE, "rb") as f:
                self.master_key = f.read()
        else:
            self.master_key = Fernet.generate_key()
            with open(MASTER_KEY_FILE, "wb") as f:
                f.write(self.master_key)
            print("WARNING: MASTER KEY GENERATED. DO NOT LOSE THIS FILE: " + os.path.abspath(MASTER_KEY_FILE))
        
        # Verify key validity
        try:
            self.fernet = Fernet(self.master_key)
        except Exception as e:
            print(f"CRITICAL ERROR: Invalid Master Key. {e}")
            sys.exit(1)

    def _init_db(self):
        """Initializes the SQLite database."""
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS keys (
                alias TEXT PRIMARY KEY,
                encrypted_key BLOB NOT NULL,
                created_at TEXT NOT NULL,
                status TEXT NOT NULL
            )
        ''')
        conn.commit()
        conn.close()

    def create_key(self, alias):
        """Generates a new Data Key, encrypts it, and stores it."""
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        
        # Check if alias exists
        cursor.execute("SELECT 1 FROM keys WHERE alias = ?", (alias,))
        if cursor.fetchone():
            print(f"Error: Key with alias '{alias}' already exists.")
            conn.close()
            return

        raw_data_key = Fernet.generate_key() 
        
        encrypted_data_key = self.fernet.encrypt(raw_data_key)
        
        timestamp = datetime.now().isoformat()
        
        cursor.execute(
            "INSERT INTO keys (alias, encrypted_key, created_at, status) VALUES (?, ?, ?, ?)",
            (alias, encrypted_data_key, timestamp, 'active')
        )
        conn.commit()
        conn.close()
        
        logging.info(f"Key '{alias}' created at {timestamp}.")
        print(f"Key '{alias}' created successfully.")

    def get_key(self, alias):
        """Retrieves and decrypts a key by alias."""
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        
        cursor.execute("SELECT encrypted_key FROM keys WHERE alias = ? AND status = 'active'", (alias,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            encrypted_key = row[0]
            try:
                decrypted_key = self.fernet.decrypt(encrypted_key)
                # Audit Log
                log_msg = f"Key '{alias}' accessed by user at {datetime.now().isoformat()}"
                logging.info(log_msg)
                return decrypted_key.decode('utf-8')
            except Exception as e:
                logging.error(f"Failed to decrypt key '{alias}': {e}")
                return f"Error: Decryption failed. {e}"
        else:
            return f"Error: Key '{alias}' not found or not active."

    def rotate_key(self, alias):
        """Rotates a key: archives the old one, creates a new one."""
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        
        cursor.execute("SELECT encrypted_key, created_at FROM keys WHERE alias = ? AND status = 'active'", (alias,))
        row = cursor.fetchone()
        
        if not row:
            print(f"Error: Active key '{alias}' not found for rotation.")
            conn.close()
            return

        timestamp_suffix = datetime.now().strftime("%Y%m%d%H%M%S")
        archived_alias = f"{alias}_v{timestamp_suffix}"
        
        version = 1
        while True:
            check_alias = f"{alias}_v{version}"
            cursor.execute("SELECT 1 FROM keys WHERE alias = ?", (check_alias,))
            if not cursor.fetchone():
                archived_alias = check_alias
                break
            version += 1
            
        cursor.execute("UPDATE keys SET alias = ?, status = 'archived' WHERE alias = ?", (archived_alias, alias))
        
        # Generate new Key
        raw_new_key = Fernet.generate_key()
        encrypted_new_key = self.fernet.encrypt(raw_new_key)
        new_timestamp = datetime.now().isoformat()
        
        cursor.execute(
            "INSERT INTO keys (alias, encrypted_key, created_at, status) VALUES (?, ?, ?, ?)",
            (alias, encrypted_new_key, new_timestamp, 'active')
        )
        
        conn.commit()
        conn.close()
        
        logging.info(f"Key '{alias}' rotated. Old key archived as '{archived_alias}'.")
        print(f"Key '{alias}' rotated successfully. Old key archived as '{archived_alias}'.")

    def audit_dump(self):
        """Prints the audit log to console."""
        if os.path.exists(AUDIT_LOG_FILE):
             with open(AUDIT_LOG_FILE, "r") as f:
                 print("\n--- AUDIT LOG ---")
                 print(f.read())
                 print("-----------------\n")
        else:
            print("No audit log found.")

def main():
    kms = KMSVault()
    
    print("--- KMS Vault Initialized ---")
    print("Commands: generate <alias>, get <alias>, rotate <alias>, audit, exit")
    
    while True:
        try:
            command_input = input("kms> ").strip().split()
            if not command_input:
                continue
                
            cmd = command_input[0].lower()
            
            if cmd == "exit":
                print("Exiting KMS Vault.")
                break
                
            elif cmd == "generate":
                if len(command_input) < 2:
                    print("Usage: generate <alias>")
                else:
                    kms.create_key(command_input[1])
                    
            elif cmd == "get":
                if len(command_input) < 2:
                    print("Usage: get <alias>")
                else:
                    key = kms.get_key(command_input[1])
                    print(f"Key: {key}")
            
            elif cmd == "rotate":
                if len(command_input) < 2:
                    print("Usage: rotate <alias>")
                else:
                    kms.rotate_key(command_input[1])
                    
            elif cmd == "audit":
                kms.audit_dump()
                
            else:
                print("Unknown command. Available: generate, get, rotate, audit, exit")
                
        except KeyboardInterrupt:
            print("\nExiting...")
            break
        except Exception as e:
            print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()
