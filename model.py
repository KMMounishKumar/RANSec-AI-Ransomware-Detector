import joblib
import numpy as np
from sklearn.ensemble import IsolationForest
import os

MODEL_DIR = "model"
MODEL_PATH = os.path.join(MODEL_DIR, "rans_model.pkl")

def train_model():
    """
    Trains the Isolation Forest model on representative data.
    Features: [cpu_percent, memory_rss, open_files_count, thread_count]
    """
    os.makedirs(MODEL_DIR, exist_ok=True)
    rng = np.random.RandomState(42)

    # 1. Benign (Normal) Data Simulation
    # Low CPU, low-to-moderate memory, few open files, few threads
    normal_cpu = rng.uniform(low=1, high=15, size=(100, 1))
    normal_mem = rng.uniform(low=50*1024*1024, high=500*1024*1024, size=(100, 1)) # 50-500 MB
    normal_files = rng.uniform(low=5, high=50, size=(100, 1))
    normal_threads = rng.uniform(low=1, high=10, size=(100, 1))
    normal_data = np.concatenate([normal_cpu, normal_mem, normal_files, normal_threads], axis=1)

    # 2. Anomaly (Ransomware) Data Simulation
    # High CPU, high memory, MANY open files, high thread count
    anomaly_cpu = rng.uniform(low=80, high=100, size=(10, 1))
    anomaly_mem = rng.uniform(low=500*1024*1024, high=1024*1024*1024, size=(10, 1)) # 500MB-1GB
    anomaly_files = rng.uniform(low=200, high=2000, size=(10, 1))
    anomaly_threads = rng.uniform(low=10, high=50, size=(10, 1))
    anomalies = np.concatenate([anomaly_cpu, anomaly_mem, anomaly_files, anomaly_threads], axis=1)

    # 3. Combine and Train
    data = np.concatenate([normal_data, anomalies], axis=0)
    model = IsolationForest(n_estimators=100, contamination=0.1, random_state=42)
    model.fit(data)
    
    joblib.dump(model, MODEL_PATH)
    print(f"Model trained and saved to {MODEL_PATH}")

def predict(feature_vector):
    """
    Predicts if a feature vector is an anomaly.
    """
    model = joblib.load(MODEL_PATH)
    sample = np.array(feature_vector).reshape(1, -1)
    
    pred = model.predict(sample)[0]  # -1 for anomaly, 1 for normal
    score = model.decision_function(sample)[0]
    
    return pred, score

if __name__ == '__main__':
    # Run this file once to train and create your model
    train_model()