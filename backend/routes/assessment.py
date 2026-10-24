"""
Path: c:/Users/Saravanan/Downloads/PsyNexus/backend/routes/assessment.py
Purpose: Flask blueprint exposing endpoints for saving assessments, generating reports, 
and calculating the final multimodal risk fusion.
"""
from flask import Blueprint, request, jsonify, current_app, send_file
from routes.auth import token_required
from services.fusion_service import calculate_final_risk
from services.report_generator import generate_assessment_pdf
from database import save_assessment, fetch_history, save_report_metadata, users_collection
from bson.objectid import ObjectId
import os

assessment_bp = Blueprint('assessment', __name__)

@assessment_bp.route('/fuse', methods=['POST'])
@token_required
def fuse(current_user_id):
    """Calculates the final mental wellness risk score using the fusion engine."""
    data = request.get_json()
    if not data:
        return jsonify({'message': 'Missing payload'}), 400
        
    v_score_raw = data.get('voice_risk_score')
    voice_risk = float(v_score_raw) if v_score_raw is not None else None
    
    t_score_raw = data.get('text_risk_score')
    text_risk = float(t_score_raw) if t_score_raw is not None else None
    
    e_score_raw = data.get('emotion_risk_score')
    emotion_risk = float(e_score_raw) if e_score_raw is not None else None
    transcript_text = data.get('transcript_text', '')
    
    result = calculate_final_risk(voice_risk, text_risk, emotion_risk, transcript_text)
    return jsonify(result), 200

@assessment_bp.route('/save', methods=['POST'])
@token_required
def save(current_user_id):
    """Saves the completed assessment and scores to MongoDB."""
    data = request.get_json()
    if not data:
        return jsonify({'message': 'Missing payload'}), 400
        
    v_score = data.get('voice_score', 0)
    t_score = data.get('text_score', 0)
    e_score = data.get('emotion_score', 0)
    f_score = data.get('final_score', 0)
    r_level = data.get('risk_level', 'Unknown')
    
    result = save_assessment(current_user_id, v_score, t_score, e_score, f_score, r_level)
    
    if result.get("status"):
        return jsonify(result), 201
    return jsonify({'message': result.get("error")}), 500

@assessment_bp.route('/history', methods=['GET'])
@token_required
def history(current_user_id):
    """Fetches the user's past assessment history from MongoDB."""
    results = fetch_history(current_user_id)
    return jsonify({'history': results}), 200

@assessment_bp.route('/history', methods=['DELETE'])
@token_required
def delete_history_route(current_user_id):
    """Deletes the user's past assessment history from MongoDB."""
    from database import delete_assessment_history
    result = delete_assessment_history(current_user_id)
    if result.get("status"):
        return jsonify(result), 200
    return jsonify({'message': 'Deletion failed'}), 500

@assessment_bp.route('/report', methods=['POST'])
@token_required
def generate_report(current_user_id):
    """Generates the PDF report and returns it as a downloadable file."""
    data = request.get_json()
    if not data:
        return jsonify({'message': 'Missing payload for report generation'}), 400
    
    # Fetch user details to inject into the PDF
    user_record = users_collection.find_one({"_id": ObjectId(current_user_id)})
    if not user_record:
        return jsonify({'message': 'User not found'}), 404
        
    user_data = {"name": user_record.get("name"), "email": user_record.get("email")}
    
    # Resolve the reports folder path
    base_dir = os.path.dirname(current_app.config['UPLOAD_FOLDER'])
    reports_folder = os.path.join(base_dir, 'reports')
    
    # Call the PDF generation service
    result = generate_assessment_pdf(data, user_data, reports_folder)
    
    if result.get("status"):
        file_path = result["file_path"]
        
        # Log this report generation in the database
        save_report_metadata(data.get('assessment_id'), current_user_id, file_path)
        
        # Stream the PDF file back to the React client
        return send_file(file_path, as_attachment=True, download_name=os.path.basename(file_path), mimetype='application/pdf')
        
    return jsonify({'message': result.get("error")}), 500
