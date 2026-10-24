"""
Path: c:/Users/Saravanan/Downloads/PsyNexus/backend/app.py
Purpose: Main entry point for the Flask backend application. It initializes the Flask server, sets up CORS for the React frontend, configures the upload folder, and acts as the root file where all future routes (blueprints) will be registered.
"""
from flask import Flask, jsonify
from flask_cors import CORS
import os
from dotenv import load_dotenv
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from werkzeug.exceptions import HTTPException

# Load environment variables from .env file if present
load_dotenv()

from config.settings import Config

def create_app():
    app = Flask(__name__)
    
    # Configure CORS - replace permissive '*' with allowed origins from ENV
    allowed_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000,http://localhost:5173").split(",")
    CORS(app, resources={r"/api/*": {"origins": allowed_origins}})
    
    # Application Configuration
    app.config['SECRET_KEY'] = Config.SECRET_KEY
    app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(__file__), 'uploads')
    # 20 MB max file size for audio/images
    app.config['MAX_CONTENT_LENGTH'] = 20 * 1024 * 1024 
    
    # Initialize Rate Limiter
    limiter_storage = os.getenv("RATELIMIT_STORAGE_URL", "memory://")
    limiter = Limiter(
        get_remote_address,
        app=app,
        default_limits=["200 per day", "50 per hour"],
        storage_uri=limiter_storage,
        in_memory_fallback_enabled=True
    )

    # Ensure the required directories exist at startup
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(os.path.join(os.path.dirname(__file__), 'reports'), exist_ok=True)
    
    # Global Error Handlers (Security: don't expose stack traces)
    @app.errorhandler(Exception)
    def handle_exception(e):
        print(f"EXCEPTION CAUGHT: {e}")
        if isinstance(e, HTTPException):
            return jsonify(error=e.description), e.code
        # Log error internally here (app.logger.error)
        return jsonify(error="An unexpected internal server error occurred."), 500

    @app.errorhandler(413)
    def request_entity_too_large(error):
        return jsonify(error="File uploaded exceeds maximum allowed size (20MB)."), 413
    
    # Root Route for Browser Testing
    @app.route('/', methods=['GET'])
    def index():
        return {'status': 'live', 'message': 'PsyNexus Backend is running!'}, 200

    # Basic Health Check Route
    @app.route('/health', methods=['GET'])
    def health_check():
        return {'status': 'healthy', 'message': 'PsyNexus API is running!'}, 200

    # Register API blueprints
    from routes.auth import auth_bp
    from routes.voice import voice_bp
    from routes.text import text_bp
    from routes.emotion import emotion_bp
    from routes.assessment import assessment_bp
    from routes.chat import chat_bp
    
    # Apply rate limiting to auth specifically
    limiter.limit("10 per minute")(auth_bp)
    
    # Register endpoints with their respective prefixes
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(voice_bp, url_prefix='/api/voice')
    app.register_blueprint(text_bp, url_prefix='/api/text')
    app.register_blueprint(emotion_bp, url_prefix='/api/emotion')
    app.register_blueprint(assessment_bp, url_prefix='/api/assessment')
    app.register_blueprint(chat_bp, url_prefix='/api/chat')

    return app

if __name__ == '__main__':
    app = create_app()
    # Disable debug mode in production via environment variable
    is_prod = os.getenv("FLASK_ENV", "development") == "production"
    app.run(host='0.0.0.0', port=5000, debug=not is_prod)
