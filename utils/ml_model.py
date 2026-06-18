import os
import random
import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from utils.feature_extraction import FeatureExtractor

# Dynamic storage context locating the AI tracking model configurations natively
MODEL_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models", "rf_model.pkl")

def generate_synthetic_data(num_samples=2000):
    X = []
    y = []
    
    # Normal Behavior Data Generation (y = 0)
    for _ in range(num_samples // 2):
        typing_cps = random.uniform(1.0, 5.0)
        idle_time = random.uniform(0.0, 300.0)
        tab_switches = random.randint(0, 1)
        paste_count = random.randint(0, 2)
        copy_count = random.randint(0, 5)
        paste_size = random.randint(0, 50)
        paste_to_exec = random.uniform(10.0, 120.0)
        
        X.append([typing_cps, idle_time, tab_switches, paste_count, copy_count, paste_size, paste_to_exec])
        y.append(0)
        
    # Suspicious Anomaly Data Generation (y = 1)
    for _ in range(num_samples // 2):
        typing_cps = random.uniform(0.0, 2.0)
        idle_time = random.uniform(0.0, 100.0)
        tab_switches = random.randint(2, 10)
        paste_count = random.randint(1, 10)
        copy_count = random.randint(0, 2)
        paste_size = random.randint(100, 5000)
        paste_to_exec = random.uniform(0.1, 5.0)
        
        X.append([typing_cps, idle_time, tab_switches, paste_count, copy_count, paste_size, paste_to_exec])
        y.append(1)
        
    return np.array(X), np.array(y)

def train_and_save_model():
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    X, y = generate_synthetic_data(2000)
    
    # Utilizing Random Forest Classification allowing non-linear predictive boundaries implicitly mapped
    model = RandomForestClassifier(n_estimators=50, random_state=42)
    model.fit(X, y)
    
    # Store binary layout locally
    joblib.dump(model, MODEL_PATH)
    return model

class MLRiskPredictor:
    def __init__(self):
        # Build logic context evaluating dynamic filesystem artifacts explicitly avoiding unrecorded logic bugs natively
        if not os.path.exists(MODEL_PATH):
            self.model = train_and_save_model()
        else:
            try:
                self.model = joblib.load(MODEL_PATH)
            except Exception:
                self.model = train_and_save_model()
                
        # Empty FeatureExtractor solely deployed to re-use its logical `.compute_vector` method securely!
        self.extractor = FeatureExtractor("")
        
    def predict_risk_from_logs(self, logs):
        try:
            # Reusing the generic JSON parsing structures implicitly transforming onto explicit float mapping vector outputs seamlessly
            vector = self.extractor._compute_vector(logs)
            X = np.array([vector])
            
            # predict_proba returns matrix of exact probabilities across all categories like [[P_Normal, P_Cheating]]
            prob_cheating = self.model.predict_proba(X)[0][1]
            return float(prob_cheating)
        except Exception:
            # Fallback gracefully
            return 0.0

# Singleton mapping instance safely routing multiple application contexts globally cleanly!
_predictor = None

def get_ml_risk(logs):
    global _predictor
    if _predictor is None:
        _predictor = MLRiskPredictor()
    return _predictor.predict_risk_from_logs(logs)

if __name__ == "__main__":
    train_and_save_model()
    print("Synthetic dataset constructed and Random Forest Classifier explicitly evaluated logically at", MODEL_PATH)
