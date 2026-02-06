import os
import time
import random
import sys
from collections import deque
from threading import Lock

# Check for watchdog and install instructions
try:
    from watchdog.observers import Observer
    from watchdog.events import FileSystemEventHandler
except ImportError:
    print("Error: 'watchdog' library not found.")
    print("Please run: pip install watchdog")
    sys.exit(1)

# Configuration
HONEYPOT_DIR = "my_documents_honeypot"
SUSPICIOUS_EXTENSIONS = {".encrypted", ".locked", ".crypt", ".wcry"}
MAX_MODIFICATIONS = 5
TIME_WINDOW = 2.0  # seconds

class RansomwareHandler(FileSystemEventHandler):
    """
    Monitors file system events for ransomware-like behavior.
    """
    def __init__(self):
        self.modification_times = deque()
        self.lock = Lock()

    def _trigger_alert(self, message):
        """Prints a high-visibility alert to the console."""
        # ANSI escape codes for Red and Bold
        RED_BOLD = "\033[1;31m"
        RESET = "\033[0m"
        print(f"{RED_BOLD}{message}{RESET}")

    def on_moved(self, event):
        """
        Triggered when a file is renamed/moved.
        Heuristic 1: Check for known ransomware extensions.
        """
        if event.is_directory:
            return

        # Check the destination path for suspicious extensions
        filename, ext = os.path.splitext(event.dest_path)
        if ext.lower() in SUSPICIOUS_EXTENSIONS:
            self._trigger_alert(
                f"⚠️ ALERT: Potential Ransomware Activity Detected! [Reason: Suspicious Extension '{ext}']\n"
                f"   File renamed to: {event.dest_path}"
            )

    def on_modified(self, event):
        """
        Triggered when a file is modified.
        Heuristic 2: Mass Modification Speed.
        """
        if event.is_directory:
            return

        current_time = time.time()
        
        with self.lock:
            # Add current timestamp
            self.modification_times.append(current_time)

            # Prune timestamps older than the window
            while self.modification_times and (current_time - self.modification_times[0] > TIME_WINDOW):
                self.modification_times.popleft()

            # Check if count exceeds threshold
            if len(self.modification_times) > MAX_MODIFICATIONS:
                self._trigger_alert(
                    f"⚠️ ALERT: Potential Ransomware Activity Detected! [Reason: Rapid Modification]\n"
                    f"   {len(self.modification_times)} modifications detected in {TIME_WINDOW} seconds."
                )
                # Clear to avoid spamming the same alert instantly, or keep it to show urgency. 
                # Clearing slightly helps readability but for safety we usually want noise. 
                # We'll clear half to throttle slightly but keep alerting if it persists.
                self.modification_times.clear() 

def setup_honeypot(directory):
    """
    Creates the honeypot directory and populates it with decoy files.
    """
    if not os.path.exists(directory):
        os.makedirs(directory)
        print(f"[*] Created honeypot directory: {directory}")
    else:
        print(f"[*] Honeypot directory exists: {directory}")

    filenames = [
        "salary_report.docx", "passwords.txt", "family_photo.jpg", 
        "financial_statements.xlsx", "private_key.pem", "work_backup.zip",
        "client_list.csv", "tax_returns_2025.pdf", "login_creds.txt", "project_secret.docx"
    ]

    print("[*] Seeding honeypot with decoy files...")
    for filename in filenames:
        filepath = os.path.join(directory, filename)
        if not os.path.exists(filepath):
            with open(filepath, "w") as f:
                # Fill with random data mimicking file size/content
                f.write("This is a decoy file. " * random.randint(10, 100))
                f.write(str(random.random()))
    
    print(f"[*] Honeypot setup complete. {len(filenames)} files ready.")

if __name__ == "__main__":
    setup_honeypot(HONEYPOT_DIR)

    event_handler = RansomwareHandler()
    observer = Observer()
    observer.schedule(event_handler, path=HONEYPOT_DIR, recursive=False)
    observer.start()

    print(f"[*] Monitoring started on {os.path.abspath(HONEYPOT_DIR)}")
    print("[*] Press Ctrl+C to stop.")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        print("\n[*] Monitoring stopped.")
    
    observer.join()
