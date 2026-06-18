import json
import os
import pandas as pd
import numpy as np

RAW_LOG_DIR = "../data/raw_logs"
PROCESSED_DIR = "../data/processed"

os.makedirs(PROCESSED_DIR, exist_ok=True)

rows = []

for file in os.listdir(RAW_LOG_DIR):
    if not file.endswith(".json"):
        continue

    with open(os.path.join(RAW_LOG_DIR, file), "r") as f:
        logs = json.load(f)

    key_intervals = []
    paste_lengths = []
    tab_switches = 0
    tab_durations = 0
    mouse_moves = 0

    for e in logs:
        if e["event"] == "key_interval":
            key_intervals.append(e["interval"])
        elif e["event"] == "paste":
            paste_lengths.append(e.get("length", 0))
        elif e["event"] == "tab_switch":
            tab_switches += 1
        elif e["event"] == "tab_return":
            tab_durations += e.get("duration", 0)
        elif e["event"] == "mouse_move":
            mouse_moves += 1

    avg_paste = np.mean(paste_lengths) if paste_lengths else 0

    # 🚨 Weak supervision (auto-labeling)
    label = 1 if (
        len(paste_lengths) >= 1 or
        tab_switches >= 2 or
        avg_paste >= 30
    ) else 0

    rows.append({
        "avg_key_interval": np.mean(key_intervals) if key_intervals else 0,
        "std_key_interval": np.std(key_intervals) if key_intervals else 0,
        "paste_count": len(paste_lengths),
        "avg_paste_length": avg_paste,
        "tab_switch_count": tab_switches,
        "avg_tab_hidden_time": tab_durations / tab_switches if tab_switches else 0,
        "mouse_move_count": mouse_moves,
        "label": label
    })

df = pd.DataFrame(rows)
df.to_csv(os.path.join(PROCESSED_DIR, "features.csv"), index=False)

print("✅ Features regenerated with auto-labels")
print(df[["paste_count", "tab_switch_count", "label"]])
