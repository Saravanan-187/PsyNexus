"""
Path: c:/Users/Saravanan/Downloads/PsyNexus/backend/run.py
Purpose: Production entry point for Gunicorn and WSGI servers.
"""
from app import create_app

app = create_app()

if __name__ == '__main__':
    # Used only if executed directly via `python run.py`. 
    # In Docker, Gunicorn imports `app` from this file.
    app.run(host='0.0.0.0', port=5000)
