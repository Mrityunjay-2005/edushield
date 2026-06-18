from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import sqlite3
import os
import json
from datetime import datetime

app = Flask(__name__)
CORS(app)

# Local isolated SQLite state securely tracking session metrics
DB_PATH = os.path.join(os.path.dirname(__file__), 'edushield_backend.db')

def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    # Student mapping table
    c.execute('''CREATE TABLE IF NOT EXISTS students
                 (username TEXT PRIMARY KEY, last_login TEXT)''')
    # Discrete session mappings dynamically linked per attempt
    c.execute('''CREATE TABLE IF NOT EXISTS sessions
                 (session_id TEXT PRIMARY KEY, username TEXT, start_time TEXT, latest_risk_score REAL, risk_category TEXT)''')
    # Tracked logical event boundaries globally mapped
    c.execute('''CREATE TABLE IF NOT EXISTS logs
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, session_id TEXT, event_type TEXT, details TEXT, timestamp TEXT)''')
    # Track historical risk score updates over time for plotting timelines natively!
    c.execute('''CREATE TABLE IF NOT EXISTS risk_history
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, session_id TEXT, timestamp TEXT, risk_score REAL)''')
    conn.commit()
    conn.close()

init_db()

@app.route('/login', methods=['POST'])
def login():
    """
    Logs an active student mapping them natively across the relational DB automatically establishing state!
    """
    data = request.json
    if not data or not data.get('username'):
        return jsonify({"error": "username parameter required"}), 400
        
    username = data.get('username')
    now = datetime.now().isoformat()
    
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT OR REPLACE INTO students (username, last_login) VALUES (?, ?)", (username, now))
    conn.commit()
    conn.close()
    
    return jsonify({"message": f"User {username} successfully initialized", "username": username})

@app.route('/api/logs', methods=['POST'])
@app.route('/upload_logs', methods=['POST'])
def upload_logs():
    """
    Ingests and parses batched log tracking streams storing structured risk boundaries intelligently.
    """
    data = request.json
    if not data:
        return jsonify({"error": "Invalid data payloads intercepted"}), 400
        
    student_id = data.get('student_id')
    session_id = data.get('session_id')
    events = data.get('events', [])
    risk_score = data.get('risk_score', 0.0)
    risk_category = data.get('risk_category', 'Low')
    
    if not session_id or not student_id:
        return jsonify({"error": "student_id and session_id tracking parameters inherently required"}), 400
        
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Lazily initialize session variables guaranteeing tracking consistency 
    c.execute("INSERT OR IGNORE INTO sessions (session_id, username, start_time, latest_risk_score, risk_category) VALUES (?, ?, ?, ?, ?)",
              (session_id, student_id, datetime.now().isoformat(), risk_score, risk_category))
              
    # Globally update instantaneous severity mappings automatically
    c.execute("UPDATE sessions SET latest_risk_score = ?, risk_category = ? WHERE session_id = ?",
              (risk_score, risk_category, session_id))
              
    # Log historical risk bounds for graphing timelines dynamically!
    c.execute("INSERT INTO risk_history (session_id, timestamp, risk_score) VALUES (?, ?, ?)",
              (session_id, datetime.now().isoformat(), risk_score))
    
    # Inject granular background chronological metrics mapped seamlessly
    for event in events:
        c.execute("INSERT INTO logs (session_id, event_type, details, timestamp) VALUES (?, ?, ?, ?)",
                  (session_id, event.get('event_type'), json.dumps(event.get('details', {})), event.get('timestamp')))
                  
    conn.commit()
    conn.close()
    
    return jsonify({"message": "Batch processed successfully", "events_recorded": len(events)})

@app.route('/get_risk_score', methods=['GET'])
def get_risk_score():
    """
    Exposes an active querying boundary for Admin panels checking specific session severity levels globally.
    """
    session_id = request.args.get('session_id')
    if not session_id:
        return jsonify({"error": "session_id parameter is logically required"}), 400
        
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT latest_risk_score, risk_category FROM sessions WHERE session_id = ?", (session_id,))
    row = c.fetchone()
    conn.close()
    
    if row:
        return jsonify({"session_id": session_id, "risk_score": row[0], "risk_category": row[1]})
    return jsonify({"error": "Secure session map was completely disjoint or not found"}), 404

@app.route('/admin/students', methods=['GET'])
def admin_students():
    """
    Aggregates all global student states exposing comprehensive risk structures for administrative UI dashboards.
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    
    c.execute('''
        SELECT s.username, s.last_login, 
               (SELECT session_id FROM sessions WHERE username = s.username ORDER BY start_time DESC LIMIT 1) as latest_session,
               (SELECT latest_risk_score FROM sessions WHERE username = s.username ORDER BY start_time DESC LIMIT 1) as risk_score,
               (SELECT risk_category FROM sessions WHERE username = s.username ORDER BY start_time DESC LIMIT 1) as risk_category
        FROM students s
    ''')
    
    rows = c.fetchall()
    conn.close()
    
    students = []
    for r in rows:
        students.append({
            "username": r['username'],
            "last_login": r['last_login'],
            "latest_session": r['latest_session'],
            "latest_risk_score": r['risk_score'],
            "latest_risk_category": r['risk_category']
        })
        
    return jsonify({"status": "success", "students": students})

@app.route('/')
def dashboard():
    """
    Renders the live Student risk metrics Dashboard visually over local deployments seamlessly!
    """
    return render_template('index.html')

@app.route('/admin/student/<username>', methods=['DELETE'])
def delete_student(username):
    """
    Purges all global trace matrices tracking specific explicit student architectures dynamically.
    """
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Cascade deletions robustly over all tracked logical artifacts securely
    c.execute("DELETE FROM risk_history WHERE session_id IN (SELECT session_id FROM sessions WHERE username = ?)", (username,))
    c.execute("DELETE FROM logs WHERE session_id IN (SELECT session_id FROM sessions WHERE username = ?)", (username,))
    c.execute("DELETE FROM sessions WHERE username = ?", (username,))
    c.execute("DELETE FROM students WHERE username = ?", (username,))
    
    conn.commit()
    conn.close()
    
    return jsonify({"message": f"Global bindings purged for {username} securely."})

@app.route('/admin/student/<session_id>/history', methods=['GET'])
def student_history(session_id):
    """
    Chronological historical event queries mapped logically for charting APIs continuously.
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT timestamp, risk_score FROM risk_history WHERE session_id = ? ORDER BY timestamp ASC", (session_id,))
    rows = c.fetchall()
    conn.close()
    
    history = [{"timestamp": r["timestamp"], "risk_score": r["risk_score"]} for r in rows]
    return jsonify({"history": history})

@app.route('/api/submit_exam', methods=['POST'])
def submit_exam():
    """
    Finalizes examination sessions archiving Python scripts identically mapping metadata!
    """
    data = request.json
    if not data:
        return jsonify({"error": "Invalid payload interception"}), 400
        
    student_id = data.get('student_id')
    session_id = data.get('session_id')
    code_content = data.get('code', '')
    
    if not student_id or not session_id:
        return jsonify({"error": "Requires absolute session identities"}), 400
        
    submission_dir = os.path.join(os.path.dirname(__file__), 'submissions')
    os.makedirs(submission_dir, exist_ok=True)
    
    filename = f"submission_{student_id}_{session_id}.py"
    filepath = os.path.join(submission_dir, filename)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(code_content)
        
    return jsonify({"message": "Valid Code Evaluation Archive Successful", "filename": filename})

if __name__ == '__main__':
    # Initializing global binding
    app.run(port=8000, debug=True)
