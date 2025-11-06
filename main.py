import time
import logging
import os
from file_monitor import RansomwareFileMonitor
from watchdog.observers import Observer

# --- NEW: Use Absolute Paths ---
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_DIR = os.path.join(PROJECT_DIR, "logs")
# --- End New ---

os.makedirs(LOG_DIR, exist_ok=True)
logging.basicConfig(
    filename=os.path.join(LOG_DIR, 'main.log'), # Use absolute path
    level=logging.INFO,
    format='%(asctime)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    force=True
)

def start_system_monitor(path_to_watch):
    if not os.path.exists(path_to_watch):
        os.makedirs(path_to_watch)
        print(f"Created directory to monitor: {path_to_watch}")
        
    print(f"[RANSec] Monitoring started at path: {path_to_watch}")
    logging.info(f"Monitoring started at {path_to_watch}")
    
    handler = RansomwareFileMonitor()
    observer = Observer()
    observer.schedule(handler, path_to_watch, recursive=True)
    observer.start()
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        logging.info("Monitoring stopped by user.")
    observer.join()

if __name__ == '__main__':
    # Use absolute path for watch directory
    watch_path = os.path.join(PROJECT_DIR, "test_data")
    start_system_monitor(watch_path)