from utils.ml_model import get_ml_risk

def calculate_risk(logs):
    """
    Computes a realtime Risk Category and Risk Score between 0 and 100.
    Combines rule-based analytics with ML inference weights natively.
    """
    rule_score = 0
    
    tab_switches = 0
    paste_count = 0
    large_paste_count = 0
    runs = 0
    
    for e in logs:
        etype = e.get("event_type")
        details = e.get("details", {})
        
        if etype == "switched_away_from_exam":
            tab_switches += 1
        elif etype == "shortcut_detected" and details.get("shortcut") == "Ctrl+V":
            paste_count += 1
            if details.get("paste_length", 0) > 50:
                large_paste_count += 1
        elif etype == "code_executed":
            runs += 1

    # Base formatting mapping normal evaluation behaviors
    if len(logs) > 10:
        rule_score += 5

    # Paste inside the same environment naturally evaluating
    if paste_count > 0 and tab_switches == 0:
        rule_score += 15

    # Large pastes are intrinsically hazardous
    if large_paste_count > 0:
        rule_score += 40
        
    # Tab switching bounds
    if tab_switches >= 2:
        rule_score += 70
    elif tab_switches == 1:
        rule_score += 30
        
    # Tab switching implicitly coupled with pasting yields critical severity
    if paste_count > 0 and tab_switches > 0:
        rule_score += 90
        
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
