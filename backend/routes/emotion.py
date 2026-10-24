"""
Path: c:/Users/Saravanan/Downloads/PsyNexus/backend/routes/emotion.py
Purpose: Flask blueprint exposing endpoints to analyze facial emotions from uploaded images.
"""
from flask import Blueprint, request, jsonify, current_app
from routes.auth import token_required
from services.emotion_service import analyze_facial_emotion
import os
import uuid

emotion_bp = Blueprint('emotion', __name__)

@emotion_bp.route('/analyze', methods=['POST'])
@token_required
def analyze(current_user_id):
    """Takes an image file (e.g., webcam snapshot) and returns extracted facial emotion scores."""
    if 'image' not in request.files:
        return jsonify({'message': 'No image file part in the request'}), 400
        
    file = request.files['image']
    if file.filename == '':
        return jsonify({'message': 'No selected image'}), 400
        
    if not file.mimetype.startswith('image/'):
        return jsonify({'message': 'Invalid file type. Only image files are allowed.'}), 415
        
    upload_folder = current_app.config['UPLOAD_FOLDER']
    
    # Give the image a secure unique name
    extension = os.path.splitext(file.filename)[1] or ".jpg"
    filename = f"face_{uuid.uuid4().hex}{extension}"
    filepath = os.path.join(upload_folder, filename)
    file.save(filepath)
    
    try:
        result = analyze_facial_emotion(filepath)
        
        if result.get("status"):
            return jsonify(result), 200
        return jsonify({'message': result.get("error")}), 500
    finally:
        if os.path.exists(filepath):
            os.remove(filepath)
