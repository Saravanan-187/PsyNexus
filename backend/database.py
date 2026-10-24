"""
Path: c:/Users/Saravanan/Downloads/PsyNexus/backend/database.py
Purpose: Handles MongoDB connection and defines data schemas/operations for users, assessments, and reports. 
Acts as the central Data Access Object (DAO) for the application.
"""
from pymongo import MongoClient
import datetime
import os
from bson.objectid import ObjectId
from config.settings import Config

# Initialize MongoDB Client
client = MongoClient(Config.MONGO_URI)
db = client['mindecho']

# Collections
users_collection = db['users']
assessments_collection = db['assessments']
reports_collection = db['reports']
safety_states_collection = db['safety_states']

# ==========================================
# SCHEMAS (Data formatting & validation)
# ==========================================

def get_user_schema(name, email, password_hash):
    """Schema for a User"""
    return {
        "name": name,
        "email": email.lower(),
        "password": password_hash,  # Hashed in the auth route
        "created_at": datetime.datetime.utcnow()
    }

def get_assessment_schema(user_id, voice_score, text_score, emotion_score, final_score, risk_level):
    """Schema for an Assessment"""
    return {
        "user_id": ObjectId(user_id) if isinstance(user_id, str) else user_id,
        "scores": {
            "voice": voice_score,
            "text": text_score,
            "emotion": emotion_score
        },
        "final_score": final_score,
        "risk_level": risk_level, # 'Low', 'Moderate', 'High'
        "timestamp": datetime.datetime.utcnow()
    }

def get_report_schema(assessment_id, user_id, file_path):
    """Schema for a Generated PDF Report"""
    return {
        "assessment_id": ObjectId(assessment_id) if isinstance(assessment_id, str) else assessment_id,
        "user_id": ObjectId(user_id) if isinstance(user_id, str) else user_id,
        "file_path": file_path,
        "created_at": datetime.datetime.utcnow()
    }

def get_safety_state_schema(user_id):
    """Default Schema for Safety State"""
    return {
        "user_id": ObjectId(user_id) if isinstance(user_id, str) else user_id,
        "critical_safety_triggered": False,
        "last_safety_event_at": None,
        "safety_event_count": 0,
        "safety_context": "None",
        "safety_state_version": 1
    }

# ==========================================
# DATABASE OPERATIONS (Implementations)
# ==========================================

def create_user(name, email, password_hash):
    """Inserts a new user into the database."""
    # Check if user already exists
    if users_collection.find_one({"email": email.lower()}):
        return {"error": "User already exists", "status": False}
    
    user_data = get_user_schema(name, email, password_hash)
    result = users_collection.insert_one(user_data)
    return {"message": "User created", "user_id": str(result.inserted_id), "status": True}

def get_user_by_email(email):
    """Fetches a user by email (Used for login)."""
    user = users_collection.find_one({"email": email.lower()})
    return user

def save_assessment(user_id, voice_score, text_score, emotion_score, final_score, risk_level):
    """Saves a new assessment record."""
    assessment_data = get_assessment_schema(user_id, voice_score, text_score, emotion_score, final_score, risk_level)
    result = assessments_collection.insert_one(assessment_data)
    return {"message": "Assessment saved", "assessment_id": str(result.inserted_id), "status": True}

def fetch_history(user_id):
    """Fetches the assessment history for a specific user."""
    history = list(assessments_collection.find({"user_id": ObjectId(user_id)}).sort("timestamp", -1))
    
    # Convert ObjectIds to strings for JSON serialization
    for record in history:
        record["_id"] = str(record["_id"])
        record["user_id"] = str(record["user_id"])
        
    return history

def delete_assessment_history(user_id):
    """Deletes all assessment history and generated reports for a specific user."""
    user_reports = list(reports_collection.find({"user_id": ObjectId(user_id)}))
    for report in user_reports:
        try:
            if os.path.exists(report["file_path"]):
                os.remove(report["file_path"])
        except Exception:
            pass
            
    reports_collection.delete_many({"user_id": ObjectId(user_id)})
    
    result = assessments_collection.delete_many({"user_id": ObjectId(user_id)})
    return {"message": f"Deleted {result.deleted_count} assessments", "status": True}

def save_report_metadata(assessment_id, user_id, file_path):
    """Saves metadata about a generated PDF report."""
    report_data = get_report_schema(assessment_id, user_id, file_path)
    result = reports_collection.insert_one(report_data)
    return {"message": "Report metadata saved", "report_id": str(result.inserted_id), "status": True}

def get_user_safety_state(user_id):
    """Fetches the safety state for a specific user, creating it if it doesn't exist."""
    state = safety_states_collection.find_one({"user_id": ObjectId(user_id)})
    if not state:
        state = get_safety_state_schema(user_id)
        result = safety_states_collection.insert_one(state)
        state["_id"] = result.inserted_id
    
    # Convert ObjectIds for JSON serialization if needed, though we mainly use the dict directly
    state["_id"] = str(state["_id"])
    state["user_id"] = str(state["user_id"])
    return state

def update_user_safety_state(user_id, new_state_data):
    """Updates the safety state for a specific user."""
    # Ensure we don't overwrite user_id or _id
    update_data = {
        k: v for k, v in new_state_data.items() 
        if k not in ["_id", "user_id"]
    }
    safety_states_collection.update_one(
        {"user_id": ObjectId(user_id)},
        {"$set": update_data},
        upsert=True
    )
    return get_user_safety_state(user_id)
