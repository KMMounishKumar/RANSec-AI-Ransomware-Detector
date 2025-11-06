import os
import shutil
import logging
import psutil
from datetime import datetime

# --- NEW: Use Absolute Paths ---
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_DIR = os.path.join(PROJECT_DIR, "logs")
QUARANTINE_DIR = os.path.join(PROJECT_DIR, "quarantine")
# --- End New ---

os.makedirs(LOG_DIR, exist_ok=True)
os.makedirs(QUARANTINE_DIR, exist_ok=True)

log_file = os.path.join(LOG_DIR, 'response.log') # Use absolute path
logging.basicConfig(
    filename=log_file,
    level=logging.INFO,
    format='%(asctime)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    force=True
)

def quarantine_file(file_path):
    try:
        if not os.path.exists(file_path):
            logging.warning(f"[QUARANTINE_SKIP] File already moved or does not exist: {file_path}")
            return
            
        filename = os.path.basename(file_path)
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        
        # Use absolute path for quarantine
        new_path = os.path.join(QUARANTINE_DIR, f"{timestamp}_{filename}")
        
        shutil.move(file_path, new_path)
        logging.info(f"[QUARANTINE] File moved: {file_path} -> {new_path}")
    except Exception as e:
        logging.error(f"[ERROR] Failed to quarantine {file_path}: {e}")

def kill_process(pid):
    try:
        if not psutil.pid_exists(pid):
            logging.warning(f"[KILL_SKIP] Process with PID {pid} does not exist.")
            return

        proc = psutil.Process(pid)
        proc_name = proc.name()
        
        proc.kill()
        
        logging.info(f"[KILL] Terminated process: PID {pid}, Name: {proc_name}")
        send_alert(f"Malicious process terminated (PID: {pid}, Name: {proc_name})")

    except psutil.NoSuchProcess:
        logging.warning(f"[KILL_SKIP] Process with PID {pid} was already gone.")
    except Exception as e:
        logging.error(f"[ERROR] Failed to kill PID {pid}: {e}")

def send_alert(message):
    logging.warning(f"[ALERT] {message}")
    print(f"[ALERT] {message}")