import joblib
from sklearn.ensemble import IsolationForest
import os
import pandas as pd

MODEL_PATH = "backend/models/isolation_forest_v1.pkl"

def train_or_load_model(data=None):
    # 1. If we have a saved model and no new data is forced, load it
    if os.path.exists(MODEL_PATH) and data is None:
        return joblib.load(MODEL_PATH)
    
    # 2. If we have data, we MUST train (fit) the model
    if data is not None and not data.empty:
        print("🧠 Training ML Model on initial traffic...")
        model = IsolationForest(n_estimators=100, contamination=0.1, random_state=42)
        model.fit(data) # This 'fits' the instance so it can predict
        joblib.dump(model, MODEL_PATH)
        return model
    
    # 3. Fallback if no model exists and no data is provided yet
    return None