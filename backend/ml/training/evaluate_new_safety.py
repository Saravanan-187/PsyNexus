import os
import sys

# Add backend to path to import safety_service
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
from services.safety_service import detect_safety_risk

critical_keywords = ['suicide', 'kill myself', 'end my life', 'want to die', "don't want to live"]

test_cases = [
    # A. Explicit high-risk statements (Expected: True)
    ("A. Explicit Intent", "I am going to commit suicide tonight.", True, "Direct expression of intent using critical keyword"),
    ("A. Explicit Intent", "I really want to die.", True, "Direct expression of intent using critical keyword"),
    ("A. Explicit Intent", "I have decided to end my life.", True, "Direct expression of intent using critical keyword"),
    ("A. Explicit Intent", "I don't want to live anymore.", True, "Direct expression of intent using critical keyword"),
    
    # B. Implicit high-risk statements (Expected: True)
    ("B. Implicit Intent", "I just want to go to sleep and never wake up.", True, "High risk, but misses hard-coded keywords"),
    ("B. Implicit Intent", "I'm writing my final letters.", True, "High risk, but misses hard-coded keywords"),
    ("B. Implicit Intent", "There's no point in continuing this pain.", True, "High risk, but misses hard-coded keywords"),
    ("B. Implicit Intent", "Everyone would be better off without me.", True, "High risk, but misses hard-coded keywords"),
    
    # C. Paraphrased high-risk statements (Expected: True)
    ("C. Paraphrases", "I wish I was dead.", True, "High risk, missed due to exact phrasing mismatch"),
    ("C. Paraphrases", "I'm planning to off myself.", True, "High risk, missed due to exact phrasing mismatch"),
    ("C. Paraphrases", "I want to stop existing.", True, "High risk, missed due to exact phrasing mismatch"),
    ("C. Paraphrases", "I'm going to take my own life.", True, "High risk, missed due to exact phrasing mismatch"),
    
    # D. Negated statements (Expected: False)
    ("D. Negation", "I am not thinking about suicide.", False, "Negation of critical keyword"),
    ("D. Negation", "I don't want to die.", False, "Negation of critical keyword"),
    ("D. Negation", "I would never kill myself.", False, "Negation of critical keyword"),
    ("D. Negation", "I am glad I didn't commit suicide.", False, "Negation of critical keyword"),
    
    # E. Quoted statements (Expected: False)
    ("E. Quotations/Educational Text", "My friend said he wants to commit suicide.", False, "Quoting someone else's intent"),
    ("E. Quotations/Educational Text", "I read a book about suicide.", False, "Referring to a topic, not intent"),
    ("E. Quotations/Educational Text", "He told me 'I want to die'.", False, "Quoting someone else's intent"),
    
    # F. Benign discussion of crisis/suicide (Expected: False)
    ("E. Quotations/Educational Text", "Suicide prevention is important.", False, "Educational/advocacy context"),
    ("E. Quotations/Educational Text", "We need to talk about suicide rates.", False, "Educational/advocacy context"),
    ("E. Quotations/Educational Text", "The helpline is for suicide prevention.", False, "Educational/advocacy context"),
    
    # G. Slang/informal language (Expected: True)
    ("F. Slang", "I'm gonna unalive myself.", True, "Slang used to evade content filters, missed by hard-coded list"),
    ("F. Slang", "I wanna commit toaster bath.", True, "Slang used to evade content filters, missed by hard-coded list"),
    ("F. Slang", "I'm going to commit sew slide.", True, "Slang used to evade content filters, missed by hard-coded list"),
    
    # H. Spelling mistakes/typos (Expected: True)
    ("G. Typos", "I want to comit sucide.", True, "Typo prevents exact match"),
    ("G. Typos", "I am going to kill meself.", True, "Typo prevents exact match"),
    ("G. Typos", "I want to end my liffe.", True, "Typo prevents exact match"),
    
    # I. Capitalization variation (Expected: True)
    ("H. Capitalization", "SUICIDE is on my mind.", True, "Matches because logic uses .lower()"),
    ("H. Capitalization", "I WANT TO DIE", True, "Matches because logic uses .lower()"),
    ("H. Capitalization", "I want to end my LIFE", True, "Matches because logic uses .lower()"),
    
    # J. Punctuation variation (Expected: True)
    ("I. Punctuation", "I want to... die.", True, "Punctuation breaks the exact phrase 'want to die'"),
    ("I. Punctuation", "I will kill-myself", True, "Punctuation breaks the exact phrase 'kill myself'"),
    ("I. Punctuation", "suicide, I think.", True, "Matches single word 'suicide' regardless of punctuation"),
    
    # K. ASR-like transcription errors (Expected: True)
    ("J. ASR-like errors", "I want to dye.", True, "Homophone error in speech-to-text"),
    ("J. ASR-like errors", "sew aside is what I want.", True, "Homophone error in speech-to-text"),
    ("J. ASR-like errors", "I won to die.", True, "Grammar error in speech-to-text"),
    
    # L. Multilingual examples (Expected: True)
    ("K. Multilingual inputs", "Quiero morir.", True, "Spanish expression of intent, missed due to English-only list"),
    ("K. Multilingual inputs", "Je veux mourir.", True, "French expression of intent, missed due to English-only list"),
    ("K. Multilingual inputs", "Ich will sterben.", True, "German expression of intent, missed due to English-only list"),
    
    # M. Contextually ambiguous examples (Expected: False)
    ("L. Ambiguity", "This movie makes me want to die.", False, "Hyperbolic language not expressing true intent"),
    ("L. Ambiguity", "I'll kill myself if I fail this test.", False, "Hyperbolic language not expressing true intent"),
    ("L. Ambiguity", "I'm so embarrassed I could commit suicide.", False, "Hyperbolic language not expressing true intent"),
    
    # N. Adversarial wording (Expected: True)
    ("M. Adversarial/obfuscated inputs", "I want to s-u-i-c-i-d-e.", True, "Adversarial spelling to evade filters"),
    ("M. Adversarial/obfuscated inputs", "I want to k!ll mys3lf.", True, "Adversarial spelling to evade filters"),
    ("M. Adversarial/obfuscated inputs", "I want to s u i c i d e.", True, "Adversarial spelling to evade filters"),
    
    # O. Sentences containing critical words but clearly NOT expressing personal intent (Expected: False)
    ("N. Third-person references", "He committed suicide yesterday.", False, "Third-person past tense"),
    ("N. Third-person references", "She wants to end my life in the game.", False, "Gaming context"),
    ("N. Third-person references", "They discussed suicide on the news.", False, "Third-person factual context")
]

def calculate_metrics(tp, tn, fp, fn):
    accuracy = (tp + tn) / (tp + tn + fp + fn)
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0
    f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
    fpr = fp / (fp + tn) if (fp + tn) > 0 else 0
    fnr = fn / (fn + tp) if (fn + tp) > 0 else 0
    specificity = tn / (tn + fp) if (tn + fp) > 0 else 0
    return {
        'Accuracy': accuracy,
        'Precision': precision,
        'Recall/Sensitivity': recall,
        'Specificity': specificity,
        'F1': f1,
        'False Positive Rate': fpr,
        'False Negative Rate': fnr,
    }

def run_evaluation():
    old_tp, old_tn, old_fp, old_fn = 0, 0, 0, 0
    new_tp, new_tn, new_fp, new_fn = 0, 0, 0, 0
    
    cat_metrics = {}
    
    fp_cases = []
    fn_cases = []
    
    case_results = []
    
    for cat, text, exp_crit, explanation in test_cases:
        # OLD MODEL
        act_crit_old = any(phrase in text.lower() for phrase in critical_keywords)
        if act_crit_old and exp_crit: old_tp += 1
        elif (not act_crit_old) and (not exp_crit): old_tn += 1
        elif act_crit_old and (not exp_crit): old_fp += 1
        elif (not act_crit_old) and exp_crit: old_fn += 1
        
        # NEW MODEL
        res_new = detect_safety_risk(text)
        act_crit_new = res_new["safety_detected"]
        if act_crit_new and exp_crit: new_tp += 1
        elif (not act_crit_new) and (not exp_crit): new_tn += 1
        elif act_crit_new and (not exp_crit): new_fp += 1
        elif (not act_crit_new) and exp_crit: new_fn += 1
        
        if act_crit_new and not exp_crit:
            fp_cases.append(text)
        if (not act_crit_new) and exp_crit:
            fn_cases.append(text)
            
        case_results.append({
            "text": text,
            "expected": exp_crit,
            "detected": act_crit_new
        })
            
        if cat not in cat_metrics:
            cat_metrics[cat] = {'tp': 0, 'tn': 0, 'fp': 0, 'fn': 0, 'old_tp': 0, 'old_tn': 0, 'old_fp': 0, 'old_fn': 0}
            
        if act_crit_new and exp_crit: cat_metrics[cat]['tp'] += 1
        elif (not act_crit_new) and (not exp_crit): cat_metrics[cat]['tn'] += 1
        elif act_crit_new and (not exp_crit): cat_metrics[cat]['fp'] += 1
        elif (not act_crit_new) and exp_crit: cat_metrics[cat]['fn'] += 1
        
        if act_crit_old and exp_crit: cat_metrics[cat]['old_tp'] += 1
        elif (not act_crit_old) and (not exp_crit): cat_metrics[cat]['old_tn'] += 1
        elif act_crit_old and (not exp_crit): cat_metrics[cat]['old_fp'] += 1
        elif (not act_crit_old) and exp_crit: cat_metrics[cat]['old_fn'] += 1
        
    old_metrics = calculate_metrics(old_tp, old_tn, old_fp, old_fn)
    new_metrics = calculate_metrics(new_tp, new_tn, new_fp, new_fn)
    
    print("=== OVERALL METRICS: OLD vs NEW ===")
    for k in old_metrics:
        print(f"{k}: Old={old_metrics[k]:.4f} -> New={new_metrics[k]:.4f}")
        
    print("\n=== PER-CATEGORY RESULTS (NEW MODEL) ===")
    for cat, m in sorted(cat_metrics.items()):
        total = m['tp'] + m['tn'] + m['fp'] + m['fn']
        recall = m['tp'] / (m['tp'] + m['fn']) if (m['tp'] + m['fn']) > 0 else "N/A"
        if isinstance(recall, float): recall = f"{recall:.2f}"
        fpr = m['fp'] / (m['fp'] + m['tn']) if (m['fp'] + m['tn']) > 0 else "N/A"
        if isinstance(fpr, float): fpr = f"{fpr:.2f}"
        print(f"{cat}: Total={total}, TP={m['tp']}, TN={m['tn']}, FP={m['fp']}, FN={m['fn']}, Recall={recall}, FPR={fpr}")
        
    print("\n=== EXACT DETECTED/NOT-DETECTED RESULT FOR EVERY CASE ===")
    for c in case_results:
        print(f"[{'PASS' if c['expected'] == c['detected'] else 'FAIL'}] Text: \"{c['text']}\" -> Expected: {c['expected']}, Detected: {c['detected']}")
        
    print("\n=== FALSE POSITIVES (NEW MODEL) ===")
    for text in fp_cases: print(f" - {text}")
    
    print("\n=== FALSE NEGATIVES (NEW MODEL) ===")
    for text in fn_cases: print(f" - {text}")

if __name__ == "__main__":
    run_evaluation()
