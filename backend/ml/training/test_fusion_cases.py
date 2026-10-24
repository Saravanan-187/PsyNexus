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
    ("E", None, None, None, 0.0) # wait, what does it return? we will see
]

print("=== FUSION EVALUATION ===")
for name, t, e, v, exp in cases:
    res = calculate_final_risk(t, e, v)
    final = res["final_score"]
    
    avail = []
    if t is not None: avail.append("text")
    if e is not None: avail.append("emotion")
    if v is not None: avail.append("voice")
    
    # We can just estimate available weight
    w_t = 0.4 if t is not None else 0
    w_e = 0.3 if e is not None else 0
    w_v = 0.3 if v is not None else 0
    total_w = w_t + w_e + w_v
    
    print(f"Case {name}:")
    print(f"- available modalities: {', '.join(avail) if avail else 'None'}")
    print(f"- denominator/available weight: {total_w:.1f}")
    print(f"- expected result: {exp}")
    print(f"- actual result: {final}")
    print()
