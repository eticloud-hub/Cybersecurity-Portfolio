import os
import time
import shutil

HONEYPOT_DIR = "my_documents_honeypot"

def simulate_ransomware():
    print("[*] Starting Ransomware Simulation...")
    
    # ensure honeypot exists
    if not os.path.exists(HONEYPOT_DIR):
        print(f"[!] Error: Honeypot directory {HONEYPOT_DIR} not found. Run the monitor first.")
        return

    # Heuristic 1: Rename a file to a suspicious extension
    print("\n[1] Simulating Suspicious Renaming (Heuristic 1)...")
    target_file = os.path.join(HONEYPOT_DIR, "passwords.txt")
    suspicious_file = os.path.join(HONEYPOT_DIR, "passwords.locked")
    
    if os.path.exists(target_file):
        try:
            os.rename(target_file, suspicious_file)
            print(f"    Renamed {target_file} -> {suspicious_file}")
            # Rename back to keep state clean(er) - wait a bit to ensure event is caught
            time.sleep(1) 
            os.rename(suspicious_file, target_file) 
        except Exception as e:
            print(f"    Error renaming: {e}")
    else:
        print(f"    Target {target_file} not found!")

    time.sleep(2)

    # Heuristic 2: Rapid Modification
    print("\n[2] Simulating Rapid Mass Modification (Heuristic 2)...")
    files = [f for f in os.listdir(HONEYPOT_DIR) if os.path.isfile(os.path.join(HONEYPOT_DIR, f))]
    
    # We need to touch > 5 files in < 2 seconds
    count = 0
    start_time = time.time()
    for fname in files[:7]: # Try 7 files
        fpath = os.path.join(HONEYPOT_DIR, fname)
        with open(fpath, "a") as f:
            f.write("\n_ENCRYPTED_CHUNK_")
        print(f"    Modified: {fname}")
        count += 1
    
    duration = time.time() - start_time
    print(f"    Modified {count} files in {duration:.4f} seconds.")

if __name__ == "__main__":
    simulate_ransomware()
