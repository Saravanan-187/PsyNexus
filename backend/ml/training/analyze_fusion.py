import os
import numpy as np
import pandas as pd
import json
import matplotlib.pyplot as plt
import seaborn as sns

output_dir = os.path.join(os.path.dirname(__file__), 'evaluation_results')
os.makedirs(output_dir, exist_ok=True)

def S_text_func(neg_prob):
    return neg_prob * 100.0

def S_voice_func(energy, rate):
    score = 20.0
    if energy < 0.05:
        score += 30.0
    if 0 < rate < 3.0:
        score += 30.0
    return min(score, 100.0)

def S_emotion_func(sad, fear, angry):
    # Depending on DeepFace, probs might be 0-100 or 0-1.
    # The user gave examples 0, 0.1, 0.25, 0.5, 0.75, 0.9, 1.0
    # and S_emotion = min(Sad + Fear + Angry, 100)
    # If the inputs are probabilities (0-1), then score is out of 1 or out of 100?
    # Based on the user prompt S_emotion = min(Sad + Fear + Angry, 100)
    # Usually DeepFace outputs percentages 0-100.
    # If we map 0-1 input, we should assume the formula uses percentage or raw.
    # We will assume input is the raw sum, and if sum is 1.0 it's 1.0.
    # Wait, if S_final = 0.3*S_emotion and S_emotion is 1.0, it's very small.
    # S_emotion must be 0-100 scale. So if sum is 1.0 (100%), score is 100.
    return min( (sad + fear + angry) * 100.0, 100.0)

def fusion(S_t, S_e, S_v, wt=0.40, we=0.30, wv=0.30, override=False):
    S_final = np.clip(wt*S_t + we*S_e + wv*S_v, 0, 100)
    if override:
        return 95.0
    return S_final

def run_analysis():
    # 2. Weight Sensitivity
    weights = {
        'A': (0.3333, 0.3333, 0.3334),
        'B': (0.40, 0.30, 0.30),
        'C': (0.50, 0.25, 0.25),
        'D': (0.25, 0.50, 0.25),
        'E': (0.25, 0.25, 0.50)
    }
    cases = [
        (20,20,20), (50,50,50), (80,80,80),
        (80,20,20), (20,80,20), (20,20,80),
        (80,60,30), (30,60,80), (60,30,80)
    ]
    
    sens_data = []
    for case in cases:
        for config_name, w in weights.items():
            f_score = fusion(case[0], case[1], case[2], w[0], w[1], w[2])
            sens_data.append({
                'Input_Text': case[0],
                'Input_Emotion': case[1],
                'Input_Voice': case[2],
                'Configuration': config_name,
                'Weight_Text': w[0],
                'Weight_Emotion': w[1],
                'Weight_Voice': w[2],
                'Final_Score': round(f_score, 2)
            })
            
    df_sens = pd.DataFrame(sens_data)
    df_sens.to_csv(os.path.join(output_dir, 'fusion_weight_sensitivity.csv'), index=False)
    
    plt.figure(figsize=(12, 6))
    df_sens['Case'] = df_sens.apply(lambda row: f"({row['Input_Text']},{row['Input_Emotion']},{row['Input_Voice']})", axis=1)
    sns.barplot(data=df_sens, x='Case', y='Final_Score', hue='Configuration')
    plt.title('Fusion Score Sensitivity to Weight Configurations')
    plt.ylabel('Final Score')
    plt.xlabel('Input Cases (Text, Emotion, Voice)')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'fusion_weight_sensitivity.png'))
    plt.close()
    
    # 3. Modality Contribution
    mod_data = []
    vals = [0, 20, 40, 60, 80, 100]
    
    # Vary Text
    for v in vals:
        f = fusion(v, 50, 50)
        mod_data.append({'Varying_Modality': 'Text', 'Input_Value': v, 'Final_Score': f})
    # Vary Emotion
    for v in vals:
        f = fusion(50, v, 50)
        mod_data.append({'Varying_Modality': 'Emotion', 'Input_Value': v, 'Final_Score': f})
    # Vary Voice
    for v in vals:
        f = fusion(50, 50, v)
        mod_data.append({'Varying_Modality': 'Voice', 'Input_Value': v, 'Final_Score': f})
        
    df_mod = pd.DataFrame(mod_data)
    df_mod.to_csv(os.path.join(output_dir, 'fusion_modality_contribution.csv'), index=False)
    
    plt.figure(figsize=(8, 6))
    sns.lineplot(data=df_mod, x='Input_Value', y='Final_Score', hue='Varying_Modality', marker='o')
    plt.title('Modality Contribution (Others fixed at 50)')
    plt.xlabel('Input Modality Score')
    plt.ylabel('Final Fusion Score')
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'fusion_modality_contribution.png'))
    plt.close()
    
    # 4. Missing Modality
    missing_data = []
    base_t, base_e, base_v = 50, 50, 50
    
    cases_miss = {
        'A. all modalities present': (base_t, base_e, base_v),
        'B. voice missing': (base_t, base_e, 0),
        'C. face missing': (base_t, 0, base_v),
        'D. text missing': (0, base_e, base_v),
        'E. text only': (base_t, 0, 0),
        'F. voice only': (0, 0, base_v),
        'G. face only': (0, base_e, 0)
    }
    
    for k, v in cases_miss.items():
        missing_data.append({
            'Scenario': k,
            'Text_Input': v[0],
            'Emotion_Input': v[1],
            'Voice_Input': v[2],
            'Final_Score': fusion(v[0], v[1], v[2])
        })
        
    df_miss = pd.DataFrame(missing_data)
    df_miss.to_csv(os.path.join(output_dir, 'fusion_missing_modality.csv'), index=False)
    
    # 5. Critical Override
    crit_scores = [40, 60, 80, 94, 96, 100]
    crit_data = []
    for c in crit_scores:
        crit_data.append({
            'Base_Score': c,
            'Without_Override': c,
            'With_Override': 95.0,
            'Discarded': True if c != 95.0 else False,
            'is_critical': True
        })
        
    # 6. Voice Threshold Analysis
    energies = [0.0499, 0.05, 0.0501]
    rates = [0.0, 2.99, 3.0, 3.01]
    voice_thresh_data = []
    for e in energies:
        for r in rates:
            voice_thresh_data.append({
                'energy_mean': e,
                'speech_rate': r,
                'voice_risk_score': S_voice_func(e, r)
            })
            
    df_vthresh = pd.DataFrame(voice_thresh_data)
    df_vthresh.to_csv(os.path.join(output_dir, 'fusion_voice_thresholds.csv'), index=False)
    
    # 7. Text Risk Mapping
    text_probs = [0, 0.1, 0.25, 0.5, 0.75, 0.9, 1.0]
    text_data = []
    for p in text_probs:
        text_data.append({
            'Negative_Probability': p,
            'Text_Risk_Score': S_text_func(p)
        })
    df_tmap = pd.DataFrame(text_data)
    df_tmap.to_csv(os.path.join(output_dir, 'fusion_text_mapping.csv'), index=False)
    
    # 8. Face Risk Mapping
    face_sum_probs = [0, 0.1, 0.25, 0.5, 0.75, 0.9, 1.0]
    face_data = []
    for p in face_sum_probs:
        face_data.append({
            'Sum_Probabilities': p,
            'Emotion_Risk_Score': S_emotion_func(p, 0, 0) # since func just sums them
        })
    df_emap = pd.DataFrame(face_data)
    df_emap.to_csv(os.path.join(output_dir, 'fusion_emotion_mapping.csv'), index=False)
    
    # Create final JSON report
    report = {
        'math_definition': {
            'S_text': 'negative_roberta_probability * 100',
            'S_voice': 'min(20 + (30 if energy_mean < 0.05 else 0) + (30 if 0 < speech_rate < 3.0 else 0), 100)',
            'S_emotion': 'min((Sad_probability + Fear_probability + Angry_probability) * 100, 100)',
            'S_final': 'clip(0.40*S_text + 0.30*S_emotion + 0.30*S_voice, 0, 100)',
            'critical_override': 'If critical keyword detected, S_final = 95.0'
        },
        'weight_sensitivity': sens_data,
        'modality_contribution': mod_data,
        'missing_modality': missing_data,
        'critical_override_analysis': crit_data,
        'voice_thresholds': voice_thresh_data,
        'text_mapping': text_data,
        'emotion_mapping': face_data,
        'limitations': [
            'Fixed weights (0.4, 0.3, 0.3) do not adapt to modality reliability or uncertainty.',
            'Heuristic voice thresholds (energy < 0.05, 0 < rate < 3) are rigid and not statistically optimized.',
            'Risk score definitions are hand-designed, not derived from ground-truth multidimensional data.',
            'Missing modality = zero severely penalizes the final score (e.g., missing voice drops final score by 15 points), which is mathematically flawed.',
            'Critical override is fixed at exactly 95, overriding potentially higher or dynamically appropriate scores.',
            'Keyword matching is substring based, prone to false positives (e.g. "not suicidal").',
            'No learned fusion mechanism (e.g. MLP or cross-attention) to capture complex interactions.',
            'No synchronized multimodal benchmark exists to validate the fusion formula.',
            'Lack of clinical validation or calibration for the final risk probability.'
        ]
    }
    
    with open(os.path.join(output_dir, 'fusion_analysis_report.json'), 'w') as f:
        json.dump(report, f, indent=4)
        
    print("Analysis complete. Files saved.")

if __name__ == '__main__':
    run_analysis()
