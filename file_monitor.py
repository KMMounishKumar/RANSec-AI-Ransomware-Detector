import psutil
import logging
import os
from watchdog.events import FileSystemEventHandler
from model import predict
from responder import quarantine_file, kill_process, send_alert

# This set will track PIDs we've already detected as malicious
detected_pids = set()

def get_process_features(process_obj):
    """Extracts the 4 features for our AI model from a process."""
    try:
        with process_obj.oneshot():
            cpu = process_obj.cpu_percent(interval=None) # Get last %
            mem = process_obj.memory_info().rss  # Physical memory
            files = len(process_obj.open_files())
            threads = process_obj.num_threads()
        return [cpu, mem, files, threads]
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        return None

def find_attacker_process():
    """
    Scans processes for the known simulator script by its name.
    """
    # Look for both spellings, just in case
    script_names = ['simulate_ransomware.py', 'simulate_ransomeware.py']

    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        if proc.info['pid'] in detected_pids or proc.info['pid'] == 0:
            continue # Skip self, system, or already detected PIDs
        
        try:
            cmdline = proc.info.get('cmdline')
            if cmdline:
                full_cmd = " ".join(cmdline).lower()
                # Check if any of our known script names are in the command line
                for script_name in script_names:
                    if script_name in full_cmd:
                        return proc.info['pid'], proc # Found it!
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return None, None

class RansomwareFileMonitor(FileSystemEventHandler):
    
    def process_event(self, event):
        if event.is_directory:
            return

        file_path = event.src_path
        
        # 1. Find the attacker's process (PID) by name
        pid, process_obj = find_attacker_process()

        if not pid or not process_obj:
            logging.info(f"[Monitor] Event on {file_path}, but no simulator process found.")
            return

        if pid in detected_pids:
            return # We already dealt with this process

        # 2. Get features for that process
        features = get_process_features(process_obj)
        if not features:
            return

        # 3. Get AI prediction
        pred, score = predict(features)
        
        log_msg = (
            f"Event: {event.event_type} | File: {file_path} | "
            f"PID: {pid} | Name: {process_obj.name()} | "
            f"Features: {features} | Score: {score:.4f} | "
            f"Prediction: {'Ransomware' if pred == -1 else 'Normal'}"
        )
        
        logging.info(log_msg)

        # 4. Take Action!
        if pred == -1: # -1 means anomaly
            detected_pids.add(pid) # Mark this PID as malicious
            alert_msg = f"RANSOMWARE DETECTED! PID: {pid} ({process_obj.name()})"
            send_alert(alert_msg)
            
            # Stop the process FIRST to prevent more damage
            kill_process(pid)
            
            # Then quarantine the file it just touched
            quarantine_file(file_path)

    def on_created(self, event):
        logging.info(f"File created: {event.src_path}")
        self.process_event(event)

    def on_modified(self, event):
        logging.info(f"File modified: {event.src_path}")
        self.process_event(event)