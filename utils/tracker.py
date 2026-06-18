import time
import json
import threading
import ctypes
import psutil
import requests
import os
import uuid
from pynput import mouse, keyboard
from datetime import datetime
from utils.risk_engine import calculate_risk

class BehaviorTracker:
    def __init__(self, student_id="unknown_student", api_endpoint="http://localhost:8000/api/logs"):
        self.student_id = student_id
        self.session_id = str(uuid.uuid4())
        self.api_endpoint = api_endpoint
        
        self.server_risk_score = 0.0
        self.server_risk_category = "Low"
        
        os.makedirs("logs", exist_ok=True)
        self.log_file = f"logs/session_{self.student_id}_{self.session_id}.json"
        
        self.inactivity_threshold = 5
        self.logs = []
        self.pending_logs = []  # Explicit batch queue
        self.lock = threading.Lock()
        
        self.last_input_time = time.time()
        self.is_idle = False
        
        # Keystroke tracking
        self.keys_pressed = 0
        self.start_time = time.time()
        
        self.mouse_listener = None
        self.keyboard_listener = None
        
        self.inactivity_timer = None
        
        # Modifier states
        self.ctrl_pressed = False
        self.last_move_log = 0
        
        # Window Tracking
        self.monitoring_active = False
        self.window_monitor_thread = None
        self.current_window = None
        self.window_switch_time = time.time()

    def log_event(self, event_type, details):
        event = {
            "timestamp": datetime.now().isoformat(),
            "student_id": self.student_id,
            "session_id": self.session_id,
            "event_type": event_type,
            "details": details
        }
        with self.lock:
            self.logs.append(event)
            self.pending_logs.append(event)

    def _flush_logs_loop(self):
        while self.monitoring_active:
            time.sleep(5.0)  # Batch updates every 5 seconds
            self._flush_now()

    def _flush_now(self):
        with self.lock:
            if not self.pending_logs:
                return
            batch_to_send = list(self.pending_logs)
            self.pending_logs.clear()
            
            try:
                with open(self.log_file, 'w') as f:
                    json.dump(self.logs, f, indent=4)
            except Exception:
                pass
                
        # Evaluate local risk inferences synchronously avoiding payload freezes dynamically
        from utils.risk_engine import calculate_risk
        local_score, local_category = calculate_risk(list(self.logs))
        
        try:
            payload = {
                "student_id": self.student_id,
                "session_id": self.session_id,
                "risk_score": local_score,
                "risk_category": local_category,
                "events": batch_to_send
            }
            # Fails safely if local endpoint resolves to nothing synchronously mapped!
            requests.post(self.api_endpoint, json=payload, timeout=2)
            
            # Formally GET explicit risk architectures dynamically verified alongside the remote connection!
            res = requests.get(f"http://localhost:8000/get_risk_score?session_id={self.session_id}", timeout=2)
            if res.status_code == 200:
                data = res.json()
                self.server_risk_score = data.get("risk_score", local_score)
                self.server_risk_category = data.get("risk_category", local_category)
            else:
                self.server_risk_score = local_score
                self.server_risk_category = local_category
                
        except requests.RequestException:
            # Revert unconditionally to explicit rule heuristics natively
            self.server_risk_score = local_score
            self.server_risk_category = local_category

    def get_risk(self):
        # Exposes the server-synchronized variables reliably yielding gracefully across UI bindings
        return getattr(self, "server_risk_score", 0.0), getattr(self, "server_risk_category", "Low")

    def update_activity(self):
        now = time.time()
        if self.is_idle:
            idle_duration = now - self.last_input_time
            self.log_event("idle_ended", {"idle_time_seconds": round(idle_duration, 2)})
            self.is_idle = False
            
        self.last_input_time = now
        self._reset_inactivity_timer()

    def _reset_inactivity_timer(self):
        if self.inactivity_timer:
            self.inactivity_timer.cancel()
        self.inactivity_timer = threading.Timer(self.inactivity_threshold, self._handle_inactivity)
        self.inactivity_timer.daemon = True
        self.inactivity_timer.start()

    def _handle_inactivity(self):
        if not self.is_idle:
            self.is_idle = True
            self.log_event("inactivity_detected", {"threshold_seconds": self.inactivity_threshold})

    # --- Mouse Callbacks ---
    def on_move(self, x, y):
        self.update_activity()
        current_time = time.time()
        # Log mouse movement once per second at most to avert excessive log file spam
        if current_time - self.last_move_log > 1.0:
            self.log_event("mouse_move", {"position": (x, y)})
            self.last_move_log = current_time

    def on_click(self, x, y, button, pressed):
        self.update_activity()
        if pressed:
            self.log_event("mouse_click", {"position": (x, y), "button": str(button)})

    # --- Keyboard Callbacks ---
    def on_press(self, key):
        self.update_activity()
        self.keys_pressed += 1
        
        elapsed = time.time() - self.start_time
        cpm = (self.keys_pressed / elapsed) * 60 if elapsed > 0 else 0
        
        # Check Ctrl modifiers
        if key in (keyboard.Key.ctrl_l, keyboard.Key.ctrl_r):
            self.ctrl_pressed = True
            
        shortcut = None
        if hasattr(key, 'char') and key.char:
            if self.ctrl_pressed and key.char.lower() == 'c':
                shortcut = "Ctrl+C"
            elif self.ctrl_pressed and key.char.lower() == 'v':
                shortcut = "Ctrl+V"
            # Some platforms emit literal control characters for shortcuts
            elif key.char == '\x03':
                shortcut = "Ctrl+C"
            elif key.char == '\x16':
                shortcut = "Ctrl+V"
                
        if shortcut:
            details = {"shortcut": shortcut}
            if shortcut == "Ctrl+V":
                paste_len = 0
                try:
                    import win32clipboard
                    win32clipboard.OpenClipboard()
                    data = win32clipboard.GetClipboardData(win32clipboard.CF_UNICODETEXT)
                    win32clipboard.CloseClipboard()
                    if data:
                        paste_len = len(data)
                except Exception:
                    try:
                        win32clipboard.CloseClipboard()
                    except Exception:
                        pass
                details["paste_length"] = paste_len
            self.log_event("shortcut_detected", details)

        # Sanitize object to string for JSON dumping
        try:
            k = key.char if hasattr(key, 'char') and key.char else str(key)
        except Exception:
            k = str(key)
        
        self.log_event("key_press", {"key": k, "typing_speed_cpm": round(cpm, 2)})

    def on_release(self, key):
        self.update_activity()
        if key in (keyboard.Key.ctrl_l, keyboard.Key.ctrl_r):
            self.ctrl_pressed = False

    def _monitor_active_window(self):
        user32 = ctypes.windll.user32
        while self.monitoring_active:
            try:
                hwnd = user32.GetForegroundWindow()
                if hwnd:
                    length = user32.GetWindowTextLengthW(hwnd)
                    buff = ctypes.create_unicode_buffer(length + 1)
                    user32.GetWindowTextW(hwnd, buff, length + 1)
                    window_title = buff.value
                    
                    pid = ctypes.c_ulong()
                    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
                    
                    app_name = "Unknown App"
                    try:
                        app_name = psutil.Process(pid.value).name()
                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        pass
                        
                    active_app = f"{app_name} - {window_title}" if window_title else app_name
                    
                    if self.current_window != active_app:
                        now = time.time()
                        if self.current_window is not None:
                            duration = now - self.window_switch_time
                            # If they were previously outside EduShield
                            if "EduShield" not in self.current_window:
                                self.log_event("returned_to_exam_app", {
                                    "app_returned_from": self.current_window,
                                    "duration_outside_seconds": round(duration, 2)
                                })
                            # If they are newly navigating away from EduShield
                            if "EduShield" not in active_app and "EduShield" in self.current_window:
                                self.log_event("switched_away_from_exam", {
                                    "switched_to_app": active_app
                                })
                                
                        self.current_window = active_app
                        self.window_switch_time = now
            except Exception:
                pass
            time.sleep(0.5)

    def start(self):
        self.monitoring_active = True
        
        # Start Window Monitor
        self.window_monitor_thread = threading.Thread(target=self._monitor_active_window, daemon=True)
        self.window_monitor_thread.start()

        # Start Log Flusher Batch routine
        self.flusher_thread = threading.Thread(target=self._flush_logs_loop, daemon=True)
        self.flusher_thread.start()

        # Start Input Listeners
        self.mouse_listener = mouse.Listener(on_move=self.on_move, on_click=self.on_click)
        self.keyboard_listener = keyboard.Listener(on_press=self.on_press, on_release=self.on_release)
        self.mouse_listener.start()
        self.keyboard_listener.start()
        
        self._reset_inactivity_timer()
        self.log_event("tracker_started", {})

    def stop(self):
        self.log_event("tracker_stopped", {})
        self.monitoring_active = False
        
        # Safely flush one last time on graceful exit
        self._flush_now()
        
        if self.mouse_listener:
            self.mouse_listener.stop()
        if self.keyboard_listener:
            self.keyboard_listener.stop()
        if self.inactivity_timer:
            self.inactivity_timer.cancel()
