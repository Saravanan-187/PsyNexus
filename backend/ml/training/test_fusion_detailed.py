import sys
import os

# Add backend to path to import fusion_service
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
from services.fusion_service import calculate_final_risk

cases = [
    ("A", 50, 50, None, 50.0),
    ("B", 50, None, None, 50.0),
    ("C", None, 50, 50, 50.0),
    ("D", 50, 50, 50, 50.0),
    ("E", None, None, None, 0.0)
]

print("=== DETAILED FUSION EVALUATION ===\n")

for name, text_val, emotion_val, voice_val, exp in cases:
    # Notice the order in calculate_final_risk is (voice, text, emotion)
    res = calculate_final_risk(voice_val, text_val, emotion_val)
    
    avail = []
    if text_val is not None: avail.append("text")
    if emotion_val is not None: avail.append("emotion")
    if voice_val is not None: avail.append("voice")
    
    breakdown = res["modality_breakdown"]
    
    numerator = breakdown["text_contribution"] + breakdown["emotion_contribution"] + breakdown["voice_contribution"]
    
    # Calculate denominator based on defaults (0.4, 0.3, 0.3)
    w_t = 0.40 if text_val is not None else 0.0
    w_e = 0.30 if emotion_val is not None else 0.0
    w_v = 0.30 if voice_val is not None else 0.0
    denominator = w_t + w_e + w_v
    
    actual_score = res["final_score"]
    
    passed = (actual_score == int(exp))
    
    print(f"[{'PASS' if passed else 'FAIL'}] Case {name}: text={text_val}, emotion={emotion_val}, voice={voice_val}")
    print(f" - available modalities: {', '.join(avail) if avail else 'None'}")
    print(f" - available weight: {denominator:.2f}")
    print(f" - numerator (weighted sum): {numerator:.2f}")
    print(f" - denominator (available weight): {denominator:.2f}")
    print(f" - final score: {actual_score}")
    print(f" - expected score: {int(exp)}")
    print(f" - actual score: {actual_score}")
    print()
