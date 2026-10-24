"""
Path: c:/Users/Saravanan/Downloads/PsyNexus/backend/config/settings.py
Purpose: Holds the configuration class to manage environment variables like MongoDB connection strings, JWT secret keys, and other application settings. This ensures sensitive strings are kept out of the main logic.
"""
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # As requested, configuring for MongoDB Atlas
    MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/mindecho")
    
    # Environment flag
    FLASK_ENV = os.getenv("FLASK_ENV", "development")
    is_prod = (FLASK_ENV == "production")

    # Security Keys
    SECRET_KEY = os.getenv("SECRET_KEY")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
    
    if is_prod:
        if not SECRET_KEY:
            raise ValueError("CRITICAL: SECRET_KEY environment variable is required in production.")
        if not JWT_SECRET_KEY:
            raise ValueError("CRITICAL: JWT_SECRET_KEY environment variable is required in production.")
    else:
        # Development fallbacks
        SECRET_KEY = SECRET_KEY or "super-secret-key-mindecho"
        JWT_SECRET_KEY = JWT_SECRET_KEY or "jwt-secret-mindecho"
    
    # LLM APIs
    OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
    
    # Paths
    BASE_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
    MODELS_FOLDER = os.path.join(BASE_DIR, 'trained_models')

    # Fusion Weights
    WEIGHT_TEXT = float(os.getenv("WEIGHT_TEXT", "0.40"))
    WEIGHT_EMOTION = float(os.getenv("WEIGHT_EMOTION", "0.30"))
    WEIGHT_VOICE = float(os.getenv("WEIGHT_VOICE", "0.30"))

    # Voice Thresholds
    VOICE_ENERGY_THRESHOLD = float(os.getenv("VOICE_ENERGY_THRESHOLD", "0.05"))
    VOICE_SPEECH_RATE_THRESHOLD = float(os.getenv("VOICE_SPEECH_RATE_THRESHOLD", "3.0"))
    VOICE_BASE_SCORE = int(os.getenv("VOICE_BASE_SCORE", "20"))
    VOICE_INCREMENT = int(os.getenv("VOICE_INCREMENT", "30"))
