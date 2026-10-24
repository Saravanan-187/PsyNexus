"""
Path: c:/Users/Saravanan/Downloads/PsyNexus/backend/services/fusion_service.py
Purpose: Multimodal Fusion Engine. Combines inputs from Voice, Text, and Facial Emotion analysis 
using a weighted algorithm to generate a single unified mental wellness risk assessment.
"""

from config.settings import Config
from services.safety_service import detect_safety_risk

def generate_explanation(final_score, text_risk, emotion_risk, voice_risk):
    """Generates a human-readable explanation of the risk assessment."""
    explanation = ""
    
    # Base explanation
    if final_score <= 30:
        explanation = "The overall assessment indicates a low risk profile. Emotional state appears stable and positive across all modalities. "
    elif final_score <= 60:
        explanation = "The assessment indicates moderate risk. There are some signs of stress or negative emotional markers present. "
    else:
        explanation = "The assessment indicates high risk, suggesting significant signs of distress, anxiety, or depressive markers. "
        
    # Determine the primary contributing modality
    if final_score > 30:
        risks = {}
        if text_risk is not None:
            risks["Spoken Content (Text Sentiment)"] = text_risk
        if emotion_risk is not None:
            risks["Facial Expressions (Micro-emotions)"] = emotion_risk
        if voice_risk is not None:
            risks["Acoustic Patterns (Voice Tone/Energy)"] = voice_risk
            
        if risks:
            dominant_modality = max(risks, key=risks.get)
            explanation += f"The highest contributing factor to this score was derived from your {dominant_modality}."
        
    return explanation

def calculate_final_risk(voice_risk_score, text_risk_score, emotion_risk_score, transcript_text=""):
    """
    Applies a weighted fusion algorithm to generate the final risk score.
    """
    # Define Weights for the Multimodal Fusion from Configuration
    WEIGHT_TEXT = max(0.0, float(Config.WEIGHT_TEXT))
    WEIGHT_EMOTION = max(0.0, float(Config.WEIGHT_EMOTION))
    WEIGHT_VOICE = max(0.0, float(Config.WEIGHT_VOICE))
    
    # Validate total weight
    if (WEIGHT_TEXT + WEIGHT_EMOTION + WEIGHT_VOICE) <= 0:
        WEIGHT_TEXT, WEIGHT_EMOTION, WEIGHT_VOICE = 0.40, 0.30, 0.30

    available_weight = 0.0
    weighted_sum = 0.0
    
    t_contrib = "N/A"
    e_contrib = "N/A"
    v_contrib = "N/A"

    if text_risk_score is not None:
        weighted_sum += (text_risk_score * WEIGHT_TEXT)
        available_weight += WEIGHT_TEXT
        t_contrib = text_risk_score * WEIGHT_TEXT

    if emotion_risk_score is not None:
        weighted_sum += (emotion_risk_score * WEIGHT_EMOTION)
        available_weight += WEIGHT_EMOTION
        e_contrib = emotion_risk_score * WEIGHT_EMOTION

    if voice_risk_score is not None:
        weighted_sum += (voice_risk_score * WEIGHT_VOICE)
        available_weight += WEIGHT_VOICE
        v_contrib = voice_risk_score * WEIGHT_VOICE

    if available_weight > 0:
        final_score = weighted_sum / available_weight
        # Round to nearest whole number for the UI
        final_score = round(final_score)
        # Clamp to boundaries just in case
        final_score = max(0, min(100, final_score))
        
        # Determine Risk Level based on requested thresholds
        if final_score <= 30:
            risk_level = "Low"
        elif final_score <= 60:
            risk_level = "Moderate"
        else:
            risk_level = "High"
            
        # Generate the contextual explanation
        explanation = generate_explanation(final_score, text_risk_score, emotion_risk_score, voice_risk_score)
    else:
        # All modalities were missing or failed
        final_score = 0
        risk_level = "Unknown"
        explanation = "Error: No valid modalities were provided for analysis. Please check your inputs or try again."
    
    # --- CRITICAL KEYWORD OVERRIDE ---
    safety_result = detect_safety_risk(transcript_text)
    is_critical = safety_result["safety_detected"]
    
    if is_critical:
        final_score = 95
        risk_level = "High"
        if available_weight == 0:
            explanation = "CRITICAL ALERT: Your assessment contained language indicating severe distress or intent to self-harm. Please reach out to emergency services or a crisis helpline immediately."
        else:
            explanation = "CRITICAL ALERT: Your assessment contained language indicating severe distress or intent to self-harm. Please reach out to emergency services or a crisis helpline immediately. " + explanation
    
    return {
        "status": True,
        "final_score": final_score,
        "risk_level": risk_level,
        "explanation": explanation,
        "modality_breakdown": {
            "text_contribution": round(t_contrib, 2) if isinstance(t_contrib, float) else t_contrib,
            "emotion_contribution": round(e_contrib, 2) if isinstance(e_contrib, float) else e_contrib,
            "voice_contribution": round(v_contrib, 2) if isinstance(v_contrib, float) else v_contrib
        },
        "safety_details": safety_result
    }
