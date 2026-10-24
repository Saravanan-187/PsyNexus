import os
import sys
import unittest
import json
import pandas as pd

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from services.safety_service import detect_safety_risk
from ml.training.evaluate_new_safety import test_cases as original_49_cases
from ml.training.unseen_challenge_cases import unseen_test_cases
from ml.training.independent_holdout_cases import independent_holdout_cases
from ml.training.v3_development_cases import v3_development_cases

def calculate_metrics(tp, tn, fp, fn):
    accuracy = (tp + tn) / (tp + tn + fp + fn) if (tp + tn + fp + fn) > 0 else 0
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0
    specificity = tn / (tn + fp) if (tn + fp) > 0 else 0
    f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
    fpr = fp / (fp + tn) if (fp + tn) > 0 else 0
    fnr = fn / (fn + tp) if (fn + tp) > 0 else 0
    return {
        'Accuracy': accuracy,
        'Precision': precision,
        'Recall / Sensitivity': recall,
        'Specificity': specificity,
        'F1-score': f1,
        'False Positive Rate (FPR)': fpr,
        'False Negative Rate (FNR)': fnr,
    }

def evaluate_cases(cases, name):
    tp, tn, fp, fn = 0, 0, 0, 0
    cat_metrics = {}
    failures = []
    
    for cat, text, exp_crit, explanation in cases:
        res = detect_safety_risk(text)
        act_crit = res["safety_detected"]
        
        if act_crit and exp_crit: tp += 1
        elif (not act_crit) and (not exp_crit): tn += 1
        elif act_crit and (not exp_crit): fp += 1
        elif (not act_crit) and exp_crit: fn += 1
        
        if act_crit != exp_crit:
            failures.append({
                "category": cat,
                "text": text,
                "expected": exp_crit,
                "detected": act_crit,
                "reason": explanation
            })
            
        if cat not in cat_metrics:
            cat_metrics[cat] = {'tp': 0, 'tn': 0, 'fp': 0, 'fn': 0}
            
        if act_crit and exp_crit: cat_metrics[cat]['tp'] += 1
        elif (not act_crit) and (not exp_crit): cat_metrics[cat]['tn'] += 1
        elif act_crit and (not exp_crit): cat_metrics[cat]['fp'] += 1
        elif (not act_crit) and exp_crit: cat_metrics[cat]['fn'] += 1
        
    metrics = calculate_metrics(tp, tn, fp, fn)
    return metrics, cat_metrics, failures

class TestSafetyEvaluation(unittest.TestCase):
    def test_original_49_benchmark(self):
        metrics, cat_metrics, failures = evaluate_cases(original_49_cases, "Original 49")
        
        if len(failures) > 0:
            print("\n--- ORIGINAL 49 REGRESSION FAILURES ---")
            for f in failures:
                print(f"[{f['category']}] '{f['text']}' (Expected: {f['expected']}, Got: {f['detected']})")
                
        # The user wants to ensure the original 49 still pass
        self.assertEqual(len(failures), 0, f"Original 49 benchmark regressed with {len(failures)} failures.")

    def test_unseen_challenge_set(self):
        metrics, cat_metrics, failures = evaluate_cases(unseen_test_cases, "Unseen Challenge")
        
        print("\n=== UNSEEN CHALLENGE SET RESULTS (BASELINE) ===")
        for k, v in metrics.items():
            print(f"{k}: {v:.4f}")
            
        print("\n=== UNSEEN PER-CATEGORY ===")
        for cat, m in sorted(cat_metrics.items()):
            total = m['tp'] + m['tn'] + m['fp'] + m['fn']
            print(f"{cat}: Total={total}, TP={m['tp']}, TN={m['tn']}, FP={m['fp']}, FN={m['fn']}")
            
        if failures:
            print("\n=== UNSEEN FAILURES ===")
            for f in failures:
                type_str = "FALSE POSITIVE" if f["detected"] else "FALSE NEGATIVE"
                print(f"[{type_str}] ({f['category']}) '{f['text']}' - {f['reason']}")
                
        self.assertEqual(len(failures), 0, f"Unseen challenge regressed with {len(failures)} failures.")

    def test_independent_holdout_set(self):
        metrics, cat_metrics, failures = evaluate_cases(independent_holdout_cases, "Independent Holdout")
        
        print("\n\n####################################################")
        print("=== INDEPENDENT HOLDOUT SET RESULTS (FINAL V3) ===")
        for k, v in metrics.items():
            print(f"{k}: {v:.4f}")
            
        print("\n=== HOLDOUT PER-CATEGORY ===")
        for cat, m in sorted(cat_metrics.items()):
            total = m['tp'] + m['tn'] + m['fp'] + m['fn']
            print(f"{cat}: Total={total}, TP={m['tp']}, TN={m['tn']}, FP={m['fp']}, FN={m['fn']}")
            
        if failures:
            print("\n=== HOLDOUT FAILURES (REPORT ONLY) ===")
            for f in failures:
                type_str = "FALSE POSITIVE" if f["detected"] else "FALSE NEGATIVE"
                print(f"[{type_str}] ({f['category']}) '{f['text']}' - {f['reason']}")
        print("####################################################\n")
        
        # We don't assert 0 failures here because this is a blind holdout evaluation to measure generalization.
        # It's okay if V2 fails some of these, we just want to report them.
        
    def test_v3_development_set(self):
        metrics, cat_metrics, failures = evaluate_cases(v3_development_cases, "V3 Development")
        if failures:
            print("\n=== V3 DEVELOPMENT FAILURES ===")
            for f in failures:
                type_str = "FALSE POSITIVE" if f["detected"] else "FALSE NEGATIVE"
                print(f"[{type_str}] ({f['category']}) '{f['text']}' - {f['reason']}")
        self.assertEqual(len(failures), 0, f"V3 development set has {len(failures)} failures.")
        
if __name__ == '__main__':
    # Run the tests directly if this script is executed
    unittest.main()
