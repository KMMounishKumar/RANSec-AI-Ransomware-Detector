import streamlit as st
import pandas as pd
import time
import os

# --- Use Absolute Paths ---
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_DIR = os.path.join(PROJECT_DIR, "logs")
# --- End ---

MAIN_LOG = os.path.join(LOG_DIR, "main.log")
RESPONSE_LOG = os.path.join(LOG_DIR, "response.log")

st.set_page_config(page_title="RANSec Dashboard", layout="wide")

st.title("🛡️ RANSec: AI Ransomware Detector Dashboard")
st.write("This dashboard automatically refreshes every 2 seconds to show live alerts and logs.")
st.info(f"Watching for logs in: {LOG_DIR}")

# Create columns for layout
col1, col2 = st.columns(2)

# Column 1: Live Alerts
with col1:
    st.header("🔴 Live Alerts")
    alert_placeholder = st.empty() # Create the placeholder *once*

# Column 2: Main Activity Log
with col2:
    st.header("📋 Main Activity Log")
    main_log_placeholder = st.empty() # Create the placeholder *once*

def read_log_file(log_file):
    """Reads a log file and returns a list of lines."""
    if not os.path.exists(log_file):
        return []
    try:
        with open(log_file, 'r') as f:
            return f.readlines()
    except Exception as e:
        return [f"Error reading log: {e}"]

# Main loop to auto-refresh the dashboard
while True:
    # --- Alerts Panel ---
    response_lines = read_log_file(RESPONSE_LOG)
    alerts = [line for line in response_lines if "[ALERT]" in line or "[KILL]" in line or "[QUARANTINE]" in line]
    alerts.reverse() # Show most recent first
    
    # --- CORRECTED USAGE: Draw *inside* the placeholder ---
    with alert_placeholder.container():
        if not alerts:
            st.success("✅ System Clear. No alerts.")
        else:
            st.warning(f"**{len(alerts)} Alert(s) Logged:**")
            # We don't need a key here because it's not an input widget.
            # We will use st.code for read-only text.
            st.code("".join(alerts[:10]), language="log")

    # --- Main Log Panel ---
    main_lines = read_log_file(MAIN_LOG)
    main_lines.reverse()
    
    # --- CORRECTED USAGE: Draw *inside* the placeholder ---
    with main_log_placeholder.container():
        st.info(f"**{len(main_lines)} Events Logged:**")
        # We use st.code here as well.
        st.code("".join(main_lines[:50]), language="log")

    time.sleep(2) # Refresh every 2 seconds