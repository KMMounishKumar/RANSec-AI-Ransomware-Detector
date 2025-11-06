import os
import time
import string
import random

# The directory to attack (must match the one in main.py)
TARGET_DIR = "test_data"
NUM_FILES_TO_CREATE = 10
ENCRYPTION_MARKER = ".encrypted"

def get_random_string(length):
    """Generates a random string for file content."""
    letters = string.ascii_lowercase
    return ''.join(random.choice(letters) for i in range(length))

def simulate_encryption():
    """
    Simulates ransomware behavior by creating and modifying files
    in the target directory.
    """
    print(f"[+] Ransomware Simulation Started...")
    print(f"[+] Target Directory: {TARGET_DIR}")
    
    if not os.path.exists(TARGET_DIR):
        os.makedirs(TARGET_DIR)
        print(f"[+] Created target directory.")

    try:
        for i in range(NUM_FILES_TO_CREATE):
            # 1. Create a new "victim" file
            file_name = f"document_{i}.txt"
            file_path = os.path.join(TARGET_DIR, file_name)
            
            # Write some dummy content
            with open(file_path, "w") as f:
                f.write(get_random_string(1024))
            
            print(f"[Simulate] Creating file: {file_path}")
            time.sleep(0.5) # Pause briefly

            # 2. "Encrypt" the file
            # This is the "on_modified" event your monitor will catch
            encrypted_content = "THIS FILE IS ENCRYPTED by FakeRansomware\n" + get_random_string(2048)
            
            with open(file_path, "w") as f:
                f.write(encrypted_content)
            
            print(f"[Simulate] Encrypting file: {file_path}")
            
            # 3. Rename the file (another common behavior)
            new_file_path = file_path + ENCRYPTION_MARKER
            os.rename(file_path, new_file_path)
            print(f"[Simulate] Renaming file to: {new_file_path}")
            
            time.sleep(1) # Wait 1 second before next file

        print("[+] Simulation finished.")

    except Exception as e:
        # This will likely be a 'Killed' error if RANSec works!
        print(f"\n[!] Simulation stopped unexpectedly: {e}")

if __name__ == '__main__':
    simulate_encryption()