# 🛡️ EduShield: Secure Coding Environment

EduShield is an advanced Python-based desktop application and centralized tracking dashboard designed to conduct secure, monitored programming exams. Engineered to combat academic dishonesty, EduShield combines real-time physical telemetry tracking, a heuristic behavioral rule engine, and an active Machine Learning Artificial Intelligence to dynamically evaluate student behavior probabilities natively.

## ✨ Features

### 💻 Desktop Exam Client (PyQt5)
*   **Secure Execution Sandbox**: Runs student Python code in an isolated, timed `subprocess`, capturing `stdout`/`stderr` safely while mitigating OS-level code executions securely.
*   **Automated Timeouts & Submission**: Features a strict configuration countdown. Upon expiration, the editor rigidly locks and asynchronously uploads the final `.py` code document securely to the backend while gracefully yielding an offline local backup.
*   **Comprehensive Telemetry (`pynput` / `pywin32`)**: Tracks typing speed (Characters Per Minute), idle times, specific keyboard shortcuts (`Ctrl+C`, `Ctrl+V`), and detailed active-window monitoring evaluating tab-switches and the continuous duration spent outside the exam boundaries.

### 🧠 Hybrid Risk Engine
*   **Intelligent Synthesized Heuristics**: Applies exponentially scaling rule-based penalties predicting behaviors including large external clipboard pasting, high-frequency tab-switching, and extended "Memorization" periods reading off-screen documents.
*   **Machine Learning Probability**: Integrates a `scikit-learn` `RandomForestClassifier` generating explicit tracking datasets into floating-point ML prediction probabilities seamlessly blending with the rules-engine determining a final `0-100` severity score mathematically.
*   **Adaptive Context Contexts**: Employs strictly formulated logging arrays easily distinguishing between safe internal code restructuring (copying from your own interface) and potentially hostile external internet scraping seamlessly!

### 📊 Admin Control Dashboard (Flask / REST API)
*   **Real-time Centralized Mapping**: A centralized HTML/Javascript web dashboard continuously pinging backend endpoints (`/admin/students`), displaying live color-coded risk bounds (Green / Yellow / Red).
*   **Timeline Probability Rendering**: Integrates `Chart.js` tracking chronological risk traces dynamically mapping the exact second an anomaly occurred straight to the DOM!
*   **Secure APIs**: Implements robust `SQLite` configurations storing active routing schemas seamlessly auto-saving python payloads mapping cascading DB purges (`DELETE /admin/student/<user>`).

## 🚀 Getting Started

### Prerequisites
*   Python 3.8+
*   Windows OS (for `pywin32` and `ctypes` active-window tracking hook access arrays)
*   Dependencies defined natively utilizing `requirements.txt`

### Installation
1. Pull the repository entirely.
2. Install the necessary pip packages concurrently natively:
```bash
pip install -r requirements.txt
```

### Running the Ecosystem

You need to execute the Admin Backend Server and the Student Desktop Application independently seamlessly.

**1. Boot the Flask Backend & Dashboard:**
```bash
python backend/app.py
```
*The Admin Dashboard will map globally. Visit `http://localhost:8000` via your standard browser catching live test evaluations actively.*

**2. Launch the Desktop Architecture:**
```bash
python main.py
```
*Login with a test parameter natively. The PyQt application will evaluate keystrokes and seamlessly synchronize analytical telemetry explicitly to your running dashboard mapping natively!*

## 📁 Architecture Overview
*   `main.py` / `ui/` -> Standard Desktop application rendering parameters natively (`PyQt5`).
*   `backend/` -> Flask API limits, HTML mapping Templates, SQL iterations natively storing student execution arrays inherently.
*   `utils/tracker.py` -> Global background execution capturing explicit mouse tracking seamlessly integrating API payloads sequentially.
*   `utils/risk_engine.py` -> Evaluates telemetry execution lists generating mathematically comprehensive behavioral scores inherently.
*   `utils/ml_model.py` -> `Scikit-Learn` pipeline pushing predictive vectors completely relying upon `feature_extraction.py`.
