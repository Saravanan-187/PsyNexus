"""
Path: c:/Users/Saravanan/Downloads/PsyNexus/backend/services/emotion_service.py
Purpose: Analyzes facial emotions from an image (webcam capture) using OpenCV and DeepFace.
Extracts confidence values for Happy, Sad, Angry, Fear, Neutral, and Surprise.
"""
import cv2
from deepface import DeepFace

def analyze_facial_emotion(image_path):
    """
    Analyzes an image to detect facial emotions and their confidence scores.
    
    Args:
        image_path (str): The absolute path to the saved image file.
        
    Returns:
        dict: A dictionary containing the predominant emotion and individual confidence scores.
    """
    try:
        # Step 1: Verify image integrity using OpenCV
        img = cv2.imread(image_path)
        if img is None:
            return {
                "status": False,
                "error": "Failed to read image file. The file might be corrupted."
            }
            
        # Step 2: Analyze using DeepFace
        # enforce_detection=False prevents the pipeline from crashing if a face isn't perfectly centered
        result = DeepFace.analyze(img_path=image_path, actions=['emotion'], enforce_detection=False)
        
        # DeepFace returns a list of dictionaries if multiple faces are found. We extract the primary face.
        face_data = result[0] if isinstance(result, list) else result
        
        raw_emotions = face_data.get('emotion', {})
        
        # Step 3: Extract the specific requested emotions
        # (DeepFace outputs confidence as a percentage, e.g., 99.98)
        target_emotions = ['happy', 'sad', 'angry', 'fear', 'neutral', 'surprise']
        
        confidence_scores = {}
        for emo in target_emotions:
            # We strictly cast to float to avoid JSON serialization errors with numpy types
            confidence_scores[emo.capitalize()] = float(raw_emotions.get(emo, 0.0))
            
        # Determine the dominant emotion strictly among our target set to maintain consistency
        predominant_emotion = max(confidence_scores, key=confidence_scores.get)
            
        return {
            "status": True,
            "predominant_emotion": predominant_emotion,
            "confidence_scores": confidence_scores
        }
        
    except ValueError as ve:
        return {
            "status": False,
            "error": f"No face detected in the image: {str(ve)}"
        }
    except Exception as e:
        return {
            "status": False,
            "error": f"Facial emotion analysis failed: {str(e)}"
        }
