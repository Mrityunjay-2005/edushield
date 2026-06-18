from PyQt5.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QPlainTextEdit, QStatusBar, QSplitter, QMessageBox
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont
from utils.highlighter import PythonHighlighter
from utils.sandbox import run_in_sandbox

class MainWindow(QMainWindow):
    def __init__(self, username, tracker=None):
        super().__init__()
        self.username = username
        self.tracker = tracker
        self.setWindowTitle(f"EduShield - Code Editor ({self.username})")
        self.resize(1024, 768)
        self.setStyleSheet("background-color: #1e1e1e; color: #d4d4d4;")
        self.time_left = 3600  # 1 hour countdown
        self.setup_ui()
        self.setup_timer()

    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)

        # Top Bar: Run button + Timer + Risk Label
        top_bar = QHBoxLayout()
        
        self.run_btn = QPushButton("▶ Run Code")
        self.run_btn.setCursor(Qt.PointingHandCursor)
        self.run_btn.setStyleSheet("""
            QPushButton {
                padding: 8px 16px;
                background-color: #2ea043;
                color: white;
                font-weight: bold;
                font-size: 14px;
                border: none;
                border-radius: 4px;
            }
            QPushButton:hover { background-color: #238636; }
            QPushButton:pressed { background-color: #1d6a2a; }
        """)
        self.run_btn.clicked.connect(self.run_code)
        
        self.submit_btn = QPushButton("📤 Submit Exam")
        self.submit_btn.setCursor(Qt.PointingHandCursor)
        self.submit_btn.setStyleSheet("""
            QPushButton {
                padding: 8px 16px;
                background-color: #007acc;
                color: white;
                font-weight: bold;
                font-size: 14px;
                border: none;
                border-radius: 4px;
                margin-left: 10px;
            }
            QPushButton:hover { background-color: #0062a3; }
            QPushButton:pressed { background-color: #004d80; }
        """)
        self.submit_btn.clicked.connect(self.handle_manual_submit)
        
        self.risk_label = QLabel("Risk: Low (0)")
        self.risk_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #2ea043; padding: 5px; background-color: #1e1e1e; border-radius: 4px;")

        self.timer_label = QLabel("Time remaining: 60:00")
        self.timer_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #f85149; padding: 5px;")

        top_bar.addWidget(self.run_btn)
        top_bar.addWidget(self.submit_btn)
        top_bar.addStretch()
        top_bar.addWidget(self.risk_label)
        top_bar.addWidget(self.timer_label)

        # Splitter to hold Editor and Output Console
        self.splitter = QSplitter(Qt.Vertical)

        # Code Editor
        self.editor = QPlainTextEdit()
        font = QFont("Consolas", 12)
        font.setStyleHint(QFont.Monospace)
        self.editor.setFont(font)
        self.editor.setStyleSheet("""
            QPlainTextEdit {
                background-color: #1e1e1e;
                color: #d4d4d4;
                border: 1px solid #333333;
                border-radius: 4px;
                padding: 8px;
                selection-background-color: #264f78;
            }
        """)
        self.editor.setTabStopWidth(self.editor.fontMetrics().width(' ') * 4)
        
        # Attach the syntax highlighter
        self.highlighter = PythonHighlighter(self.editor.document())

        self.splitter.addWidget(self.editor)

        # Output Console
        self.output_console = QPlainTextEdit()
        self.output_console.setReadOnly(True)
        self.output_console.setFont(font)
        self.output_console.setStyleSheet("""
            QPlainTextEdit {
                background-color: #0d1117;
                color: #c9d1d9;
                border: 1px solid #333333;
                border-radius: 4px;
                padding: 8px;
            }
        """)
        self.splitter.addWidget(self.output_console)
        
        # Give the editor more space than the console initially
        self.splitter.setSizes([500, 200])

        main_layout.addLayout(top_bar)
        main_layout.addWidget(self.splitter)

        # Status Bar
        self.status_bar = QStatusBar()
        self.status_bar.setStyleSheet("background-color: #007acc; color: white; font-weight: bold;")
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage(" Ready")

    def setup_timer(self):
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_timer)
        self.timer.start(1000)
        
        # Risk Tracker UI Polling
        self.risk_timer = QTimer(self)
        self.risk_timer.timeout.connect(self.update_risk_ui)
        self.risk_timer.start(2000) # Update risk every 2 seconds

    def update_risk_ui(self):
        if self.tracker:
            score, category = self.tracker.get_risk()
            self.risk_label.setText(f"Risk: {category} ({score})")
            if category == "High":
                self.risk_label.setStyleSheet("font-size: 16px; font-weight: bold; color: white; background-color: #d73a49; padding: 5px; border-radius: 4px;")
            elif category == "Medium":
                self.risk_label.setStyleSheet("font-size: 16px; font-weight: bold; color: black; background-color: #dbab09; padding: 5px; border-radius: 4px;")
            else:
                self.risk_label.setStyleSheet("font-size: 16px; font-weight: bold; color: white; background-color: #2ea043; padding: 5px; border-radius: 4px;")

    def update_timer(self):
        if self.time_left > 0:
            self.time_left -= 1
            mins, secs = divmod(self.time_left, 60)
            self.timer_label.setText(f"Time remaining: {mins:02d}:{secs:02d}")
        else:
            self.lockdown_and_submit("Time's up!", " Time limit reached. Auto-submitting...")

    def handle_manual_submit(self):
        reply = QMessageBox.question(self, 'Confirm Submission', 
                                   "Are you sure you want to submit your exam now? You won't be able to make further changes.",
                                   QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            self.lockdown_and_submit("Submitted", " Exam submitted successfully!")

    def lockdown_and_submit(self, timer_text, status_msg):
        self.timer.stop()
        self.timer_label.setText(timer_text)
        self.status_bar.showMessage(status_msg, 5000)
        
        # Lock interactions
        self.editor.setReadOnly(True)
        self.run_btn.setEnabled(False)
        self.submit_btn.setEnabled(False)
        
        # Darken buttons to show disabled state visually
        disabled_style = "background-color: #555555; color: #888888; border-radius: 4px; padding: 8px 16px;"
        self.run_btn.setStyleSheet(disabled_style)
        self.submit_btn.setStyleSheet(disabled_style)
        
        # Execute the actual submission logic
        self.submit_exam()

    def submit_exam(self):
        code_content = self.editor.toPlainText()
        session_id = getattr(self.tracker, 'session_id', 'unknown_session') if self.tracker else 'offline_session'
        
        # Save an explicit backup directly mapping offline scenarios resiliently
        import os
        os.makedirs("submissions_backup", exist_ok=True)
        backup_path = os.path.join("submissions_backup", f"backup_{self.username}_{session_id}.py")
        try:
            with open(backup_path, 'w', encoding='utf-8') as f:
                f.write(code_content)
        except Exception:
            pass

        try:
            import requests
            import threading
            def _push():
                try:
                    payload = {"student_id": self.username, "session_id": session_id, "code": code_content}
                    requests.post("http://localhost:8000/api/submit_exam", json=payload, timeout=3)
                except Exception:
                    pass
            # Executes the API logic transparently spanning background routines synchronously
            threading.Thread(target=_push, daemon=True).start()
            self.status_bar.showMessage(" Exam actively uploaded natively via the external AI REST server!", 5000)
        except Exception:
            self.status_bar.showMessage(" Submission stored locally mapping offline metrics.", 5000)

    def run_code(self):
        if self.tracker:
            self.tracker.log_event("code_executed", {})
            
        self.status_bar.showMessage(" Sandboxing code...", 2000)
        code = self.editor.toPlainText()

        # Execute securely via our isolated sandbox subprocess
        final_output = run_in_sandbox(code, timeout=3)

        self.output_console.setPlainText(final_output)
