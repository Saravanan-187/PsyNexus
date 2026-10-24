"""
Path: c:/Users/Saravanan/Downloads/PsyNexus/backend/routes/chat.py
Purpose: Exposes the multimodal therapy endpoint.
"""
import os
import uuid
from flask import Blueprint, request, jsonify, current_app
from routes.auth import token_required
from services.speech_service import process_audio_to_text
from services.emotion_service import analyze_facial_emotion
from services.voice_service import analyze_voice_features
from services.text_service import analyze_text_sentiment
from services.fusion_service import calculate_final_risk
from services.chat_service import generate_therapist_response
from database import get_user_safety_state, update_user_safety_state
import json

chat_bp = Blueprint('chat', __name__)

@chat_bp.route('/message', methods=['POST'])
@token_required
def process_chat_message(current_user_id):
    """
    Receives an audio blob, an optional face blob, and chat history.
    Executes multimodal fusion and returns the AI reply + risk score.
    """
    if 'audio' not in request.files:
        return jsonify({'message': 'No audio file provided'}), 400
        
    audio_file = request.files['audio']
    image_file = request.files.get('image') # Optional
    
    try:
        # Parse history from form data
        chat_history_str = request.form.get('history', '[]')
        chat_history = json.loads(chat_history_str)
        previous_summary = request.form.get('summary', '')
    except json.JSONDecodeError:
        chat_history = []
        previous_summary = ""
        
    # Always get safety state from backend source of truth
    safety_state = get_user_safety_state(current_user_id)

    upload_folder = current_app.config['UPLOAD_FOLDER']
    os.makedirs(upload_folder, exist_ok=True)
    
    audio_filepath = None
    image_path = None
    
    try:
        # 1. Process Audio -> Transcript
        speech_result = process_audio_to_text(audio_file, upload_folder)
        if not speech_result.get("status"):
            # Speech service now returns file_path even on error so we can clean it up
            if "file_path" in speech_result:
                audio_filepath = speech_result["file_path"]
            return jsonify({'message': speech_result.get("error")}), 500
            
        transcript = speech_result.get("text")
        audio_filepath = speech_result.get("file_path")
        
        # 2. Extract Acoustic Features
        voice_risk = None
        voice_result = analyze_voice_features(audio_filepath)
        if voice_result.get("status"):
            voice_risk = voice_result.get("risk_score", 0)
            
        # 3. Extract Text Sentiment
        text_risk = None
        text_result = analyze_text_sentiment(transcript)
        if text_result.get("status"):
            neg_score = text_result.get("confidence_scores", {}).get("Negative", 0)
            text_risk = neg_score * 100
            
        # 4. Extract Facial Emotion (If image provided)
        emotion_risk = None
        if image_file:
            image_filename = f"face_{uuid.uuid4().hex}.jpg"
            image_path = os.path.join(upload_folder, image_filename)
            image_file.save(image_path)
            
            emotion_result = analyze_facial_emotion(image_path)
            if emotion_result.get("status"):
                scores = emotion_result.get("confidence_scores", {})
                e_score = scores.get("Sad", 0) + scores.get("Fear", 0) + scores.get("Angry", 0)
                emotion_risk = min(e_score, 100)
                
        # 5. Multimodal Fusion
        fusion_result = calculate_final_risk(voice_risk, text_risk, emotion_risk, transcript)
        
        # 6. Generate Therapist Response
        llm_result = generate_therapist_response(transcript, chat_history, previous_summary, safety_state)
        ai_reply = llm_result.get("reply", "I'm having trouble connecting right now, but I hear you.")
        new_summary = llm_result.get("summary", previous_summary)
        
        updated_safety_state = llm_result.get("safety_state", safety_state)
        if updated_safety_state.get("critical_safety_triggered") and updated_safety_state.get("safety_event_count", 0) > safety_state.get("safety_event_count", 0):
            # Only update if the event count increased
            update_user_safety_state(current_user_id, updated_safety_state)
        
        return jsonify({
            "user_message": transcript,
            "ai_reply": ai_reply,
            "summary": new_summary,
            "safety_state": updated_safety_state,
            "fusion_result": fusion_result
        }), 200
        
    finally:
        # Cleanup temp files to save space
        try:
            if audio_filepath and os.path.exists(audio_filepath): 
                os.remove(audio_filepath)
            if image_path and os.path.exists(image_path): 
                os.remove(image_path)
        except Exception:
            pass
