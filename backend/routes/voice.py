"""
Path: c:/Users/Saravanan/Downloads/PsyNexus/backend/routes/voice.py
Purpose: Flask blueprint exposing endpoints for uploading audio files to trigger 
Whisper speech-to-text transcription and Librosa acoustic feature extraction.
"""
from flask import Blueprint, request, jsonify, current_app
from routes.auth import token_required
from services.speech_service import process_audio_to_text
from services.voice_service import analyze_voice_features
import os
import uuid

voice_bp = Blueprint('voice', __name__)

@voice_bp.route('/transcribe', methods=['POST'])
@token_required
def transcribe(current_user_id):
    """Takes an audio file and returns the transcribed text via Whisper."""
    if 'audio' not in request.files:
        return jsonify({'message': 'No audio file part in the request'}), 400
        
    file = request.files['audio']
    if file.filename == '':
        return jsonify({'message': 'No selected file'}), 400
        
    upload_folder = current_app.config['UPLOAD_FOLDER']
    
    # Validate MIME type
    if not file.mimetype.startswith('audio/'):
        return jsonify({'message': 'Invalid file type. Only audio files are allowed.'}), 415
        
    result = process_audio_to_text(file, upload_folder)
    
    # process_audio_to_text saves a file and returns its path in result["file_path"]
    try:
        if result.get("status"):
            return jsonify(result), 200
        return jsonify({'message': result.get("error")}), 500
    finally:
        if "file_path" in result and os.path.exists(result["file_path"]):
            os.remove(result["file_path"])

@voice_bp.route('/analyze', methods=['POST'])
@token_required
def analyze(current_user_id):
    """Takes an audio file and returns extracted acoustic features via Librosa."""
    if 'audio' not in request.files:
        return jsonify({'message': 'No audio file part'}), 400
        
    file = request.files['audio']
    if not file.mimetype.startswith('audio/'):
        return jsonify({'message': 'Invalid file type. Only audio files are allowed.'}), 415
        
    upload_folder = current_app.config['UPLOAD_FOLDER']
    
    # Save the file temporarily
    filename = f"acoustic_{uuid.uuid4().hex}.wav"
    filepath = os.path.join(upload_folder, filename)
    file.save(filepath)
    
    # Retrieve optional transcript text if it was sent by the client
    transcript = request.form.get('transcript', None)
    
    try:
        result = analyze_voice_features(filepath, transcript_text=transcript)
        if result.get("status"):
            return jsonify(result), 200
        return jsonify({'message': result.get("error")}), 500
    finally:
        if os.path.exists(filepath):
            os.remove(filepath)
