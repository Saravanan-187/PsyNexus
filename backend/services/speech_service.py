import os
import uuid
import whisper
import warnings
import librosa
import numpy as np

# Suppress some common Whisper warnings for cleaner logs
warnings.filterwarnings("ignore", category=UserWarning)

# Model variable to hold the Whisper model
_whisper_model = None
_loaded_model_name = None

def get_whisper_model():
    global _whisper_model, _loaded_model_name
    # Defaults to 'small.en' for high English accuracy on CPU; configurable via WHISPER_MODEL
    target_model = os.getenv("WHISPER_MODEL", "small.en")
    
    if _whisper_model is None or _loaded_model_name != target_model:
        print(f"Loading OpenAI Whisper '{target_model}' model for speech transcription...")
        try:
            _whisper_model = whisper.load_model(target_model)
            _loaded_model_name = target_model
        except Exception as e:
            print(f"Notice: Failed to load '{target_model}', falling back to 'base.en': {e}")
            try:
                _whisper_model = whisper.load_model("base.en")
                _loaded_model_name = "base.en"
            except Exception as e2:
                print(f"Notice: Falling back to cached 'base' model: {e2}")
                _whisper_model = whisper.load_model("base")
                _loaded_model_name = "base"
            
    return _whisper_model

def process_audio_to_text(audio_file_obj, upload_folder):
    """
    Saves an uploaded audio file and transcribes it using Whisper.
    
    Args:
        audio_file_obj: The file object from Flask's request.files
        upload_folder: The directory path where the audio should be temporarily saved
        
    Returns:
        dict: A dictionary containing the transcript, detected language, and saved file path.
    """
    if not audio_file_obj:
        return {"error": "No audio file provided", "status": False}

    # Generate a unique secure filename to prevent overwrites
    file_extension = os.path.splitext(audio_file_obj.filename)[1]
    if not file_extension:
        file_extension = ".wav"  # fallback extension
        
    unique_filename = f"audio_{uuid.uuid4().hex}{file_extension}"
    file_path = os.path.join(upload_folder, unique_filename)
    
    try:
        # Step 1: Save audio to disk
        audio_file_obj.save(file_path)
        
        # Step 2: Load audio with librosa to bypass Whisper's internal ffmpeg dependency
        # Whisper requires exactly 16000Hz mono floating-point numpy array
        audio_array, _ = librosa.load(file_path, sr=16000, mono=True)
        
        # Step 2b: Audio amplitude normalization
        # Scales soft or quiet voices to full dynamic range so Whisper can hear every word clearly
        if len(audio_array) > 0:
            max_amp = float(np.max(np.abs(audio_array)))
            if max_amp > 0.01:
                audio_array = (audio_array / max_amp).astype(np.float32)

        # Step 3: Run Whisper on the numpy array to generate transcript with accuracy-tuned parameters
        model = get_whisper_model()
        result = model.transcribe(
            audio_array,
            language="en",
            initial_prompt="This is a therapy conversation with Dr. Nexi discussing feelings, emotions, mental health, thoughts, and wellness.",
            temperature=0.0,
            condition_on_previous_text=False,
            no_speech_threshold=0.6,
            fp16=False
        )
        
        return {
            "status": True,
            "text": result["text"].strip(),
            "transcript": result["text"].strip(),
            "detected_language": result.get("language", "unknown"),
            "file_path": file_path
        }
        
    except Exception as e:
        return {
            "status": False,
            "error": f"Failed to process audio: {str(e)}",
            "file_path": file_path
        }
