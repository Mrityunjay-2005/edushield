import os
import random
import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from utils.feature_extraction import FeatureExtractor

# Dynamic storage context locating the AI tracking model configurations natively
MODEL_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models", "rf_model.pkl")

def generate_synthetic_data(num_samples=5000):
    X = []
    y = []
    
    # Secure Normal Behaviors (y = 0)
    for _ in range(num_samples // 2):
        typing_cps = random.uniform(1.5, 6.0)
        idle_time = random.uniform(0.0, 600.0)  # Thinking is normal
        tab_switches = random.randint(0, 3)     # A few accidental tab switches are perfectly expected
        paste_count = random.randint(0, 3)      # Minor internal copy-pastes
        copy_count = random.randint(0, 10)      
        paste_size = random.randint(0, 150)     # Small snippets are structurally fine
        paste_to_exec = random.uniform(15.0, 300.0) # They read and integrate the code BEFORE executing
        
        X.append([typing_cps, idle_time, tab_switches, paste_count, copy_count, paste_size, paste_to_exec])
        y.append(0)
        
    # Explicit Suspicious Behaviors (y = 1)
    for _ in range(num_samples // 2):
        typing_cps = random.uniform(0.0, 1.0)   # Barely typing natively
        idle_time = random.uniform(0.0, 50.0)
        tab_switches = random.randint(5, 15)    # Constantly flipping between Chrome/GPT and the Editor
        paste_count = random.randint(3, 10)
        copy_count = random.randint(0, 2)
        paste_size = random.randint(400, 8000)  # Dropping massive structural blocks
        paste_to_exec = random.uniform(0.1, 3.0) # Pasting AND IMMEDIATELY executing it
        
        X.append([typing_cps, idle_time, tab_switches, paste_count, copy_count, paste_size, paste_to_exec])
        y.append(1)
        
    return np.array(X), np.array(y)

def train_and_save_model():
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    X, y = generate_synthetic_data(5000)
    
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
