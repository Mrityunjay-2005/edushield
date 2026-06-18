import pandas as pd
import joblib
import os
from sklearn.ensemble import RandomForestClassifier

DATA_PATH = "../data/processed/features.csv"
MODEL_DIR = "../models"

os.makedirs(MODEL_DIR, exist_ok=True)

# Load data
df = pd.read_csv(DATA_PATH)

X = df.drop("label", axis=1)
y = df["label"]

# Train on full dataset (small-data mode)
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)

model.fit(X, y)

# Save model
model_path = os.path.join(MODEL_DIR, "cheating_model.pkl")
joblib.dump(model, model_path)

print("✅ Model trained using full dataset")
print("Model saved at:", model_path)
