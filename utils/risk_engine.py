from utils.ml_model import get_ml_risk

def calculate_risk(logs):
    """
    Computes a realtime Risk Category and Risk Score between 0 and 100.
    Combines rule-based analytics with ML inference weights natively.
    """
    rule_score = 0
    
    tab_switches = 0
    external_paste_count = 0
    internal_paste_count = 0
    large_external_paste_count = 0
    runs = 0
    
    app_focused = True
    last_copied_inside = False # Assume external clipboard context mapping until confirmed safely natively
    
    total_time_outside = 0.0
    max_time_outside = 0.0
    
    for e in logs:
        etype = e.get("event_type")
        details = e.get("details", {})
        
        if etype == "switched_away_from_exam":
            app_focused = False
            tab_switches += 1
        elif etype == "returned_to_exam_app":
            app_focused = True
            duration_outside = details.get("duration_outside_seconds", 0.0)
            total_time_outside += duration_outside
            if duration_outside > max_time_outside:
                max_time_outside = duration_outside
            
        elif etype == "shortcut_detected":
            shortcut = details.get("shortcut")
            if shortcut == "Ctrl+C":
                last_copied_inside = app_focused
            elif shortcut == "Ctrl+V":
                if last_copied_inside and app_focused:
                    internal_paste_count += 1
                else:
                    external_paste_count += 1
                    if details.get("paste_length", 0) > 50:
                        large_external_paste_count += 1
                        
        elif etype == "code_executed":
            runs += 1

    # Base formatting mapping normal evaluation behaviors
    if len(logs) > 10:
        rule_score += 5

    # Safe internal code-block restructures mapping slightly gracefully
    if internal_paste_count > 0:
        rule_score += min(internal_paste_count * 2, 10)

    # Paste outside the environment naturally evaluating
    if external_paste_count > 0 and tab_switches == 0:
        rule_score += 15

    # Large pastes are intrinsically hazardous
    if large_external_paste_count > 0:
        rule_score += 40
        
    # Exponential Tab switching heuristics (Eliminating rigid false-positives)
    if tab_switches >= 5:
        rule_score += 80
    elif tab_switches >= 3:
        rule_score += 40
    elif tab_switches == 2:
        rule_score += 15
    elif tab_switches == 1:
        # A single tab switch is entirely normative and shouldn't heavily spike risk
        rule_score += 0
        
    # Catches the "Memorization Loophole": Staying outside the app purely to read/copy on paper!
    if max_time_outside >= 60:
        rule_score += 85  # Over a minute explicitly reading a single external page
    elif max_time_outside >= 30:
        rule_score += 45  # Extended reading session
    elif max_time_outside >= 15:
        rule_score += 20  # Enough time to read and memorize a specific line
        
    # Coupling massive tabs + massive external pasting yields absolutely critical inferences
    if external_paste_count >= 2 and tab_switches >= 3:
        rule_score += 85
    elif external_paste_count > 0 and tab_switches > 0:
        # Reduced penalty for mild overlaps securely omitting false positives natively
        rule_score += 30
        
    # Evaluation attempt anomaly tracking
    if runs == 1:
        rule_score += 10
        
    # Limit rule_score rigidly within expected percentage bindings
    rule_score = min(rule_score, 100)
    
    # Machine Learning Inference Probabilities
    ml_prob = get_ml_risk(logs)
    ml_score = ml_prob * 100.0
    
    # Amalgamated Weighted Scores: 70% Rules | 30% Model Inference
    final_score = (0.7 * rule_score) + (0.3 * ml_score)
    final_score = round(final_score, 2)
    
    if final_score >= 70:
        category = "High"
    elif final_score >= 35:
        category = "Medium"
    else:
        category = "Low"
        
    return final_score, category
