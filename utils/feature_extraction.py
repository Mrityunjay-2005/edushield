import json
from datetime import datetime

class FeatureExtractor:
    def __init__(self, log_file_path):
        self.log_file_path = log_file_path
        
    def extract_features(self):
        try:
            with open(self.log_file_path, 'r', encoding='utf-8') as f:
                logs = json.load(f)
            return self._compute_vector(logs)
        except Exception as e:
            return {"error": str(e)}
        
    def _compute_vector(self, logs):
        typing_speed_cpm = 0.0
        total_idle_time = 0.0
        tab_switches = 0
        copy_count = 0
        paste_count = 0
        total_paste_size = 0
        
        last_paste_time = None
        paste_to_exec_times = []
        
        app_focused = True
        last_copied_inside = False
        
        for e in logs:
            event_type = e.get("event_type")
            details = e.get("details", {})
            timestamp_str = e.get("timestamp")
            
            if not timestamp_str:
                continue
                
            try:
                dt = datetime.fromisoformat(timestamp_str)
            except ValueError:
                continue
                
            if event_type == "switched_away_from_exam":
                tab_switches += 1
                app_focused = False
            elif event_type == "returned_to_exam_app":
                app_focused = True
                
            elif event_type == "key_press":
                speed = details.get("typing_speed_cpm", 0.0)
                if speed > typing_speed_cpm:
                    typing_speed_cpm = speed # Tracking peak typing speeds internally
                    
            elif event_type == "idle_ended":
                idle_time = details.get("idle_time_seconds", 0)
                total_idle_time += idle_time
                
            elif event_type == "shortcut_detected":
                shortcut = details.get("shortcut", "")
                if shortcut == "Ctrl+C":
                    copy_count += 1
                    last_copied_inside = app_focused
                elif shortcut == "Ctrl+V":
                    if last_copied_inside and app_focused:
                        pass # Internal context copy-pastes explicitly omit ML Cheating triggers!
                    else:
                        paste_count += 1
                        total_paste_size += details.get("paste_length", 0)
                        last_paste_time = dt
                    
            elif event_type == "code_executed":
                if last_paste_time:
                    diff = (dt - last_paste_time).total_seconds()
                    paste_to_exec_times.append(diff)
                    last_paste_time = None
                    
        # Metric Formatting
        avg_paste_to_exec = 0.0
        if paste_to_exec_times:
            avg_paste_to_exec = sum(paste_to_exec_times) / len(paste_to_exec_times)
            
        typing_speed_cps = typing_speed_cpm / 60.0
            
        # Export structured vector perfectly suitable for ML pipelining
        vector = [
            round(typing_speed_cps, 4),        # 0: Typing speed (characters per second)
            round(total_idle_time, 2),         # 1: Idle time duration (seconds)
            tab_switches,                      # 2: Number of tab switches away
            paste_count,                       # 3: Paste frequency
            copy_count,                        # 4: Copy frequency
            total_paste_size,                  # 5: Paste size aggregate (total length of pasted text)
            round(avg_paste_to_exec, 2)        # 6: Average time between a paste and execution (seconds)
        ]
        
        return vector

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        extractor = FeatureExtractor(sys.argv[1])
        print(extractor.extract_features())
    else:
        print("Usage: python feature_extraction.py <path_to_json_log>")
