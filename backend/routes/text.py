"""
Path: c:/Users/Saravanan/Downloads/PsyNexus/backend/routes/text.py
Purpose: Flask blueprint exposing endpoints to analyze text sentiment using HuggingFace.
"""
from flask import Blueprint, request, jsonify
from routes.auth import token_required
from services.text_service import analyze_text_sentiment

text_bp = Blueprint('text', __name__)

@text_bp.route('/analyze', methods=['POST'])
@token_required
def analyze(current_user_id):
    """Takes transcribed text payload and returns sentiment scores."""
    data = request.get_json()
    
    if not data or 'text' not in data:
        return jsonify({'message': 'Missing text parameter in JSON payload'}), 400
        
    result = analyze_text_sentiment(data['text'])
    
    if result.get("status"):
        return jsonify(result), 200
    return jsonify({'message': result.get("error")}), 500
