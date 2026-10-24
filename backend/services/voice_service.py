"""
Path: c:/Users/Saravanan/Downloads/PsyNexus/backend/services/voice_service.py
Purpose: Extracts acoustic features from voice recordings (Pitch, Energy, MFCC, ZCR, etc.) using the Librosa library. These features act as inputs for the voice-based machine learning models to detect emotional markers.
"""
import librosa
import numpy as np

def analyze_voice_features(file_path, transcript_text=None):
    """
    Analyzes the audio file and extracts key acoustic features.
    
    Args:
        file_path (str): The absolute path to the saved audio file.
        transcript_text (str, optional): The transcribed text from Whisper, if available.
        
    Returns:
        dict: A structured dictionary containing the mean values of the extracted features.
    """
    try:
        # Load the audio file (sr=22050 is the default librosa sample rate)
        y, sr = librosa.load(file_path, sr=22050)
        
        # 1. Pitch (Fundamental Frequency via piptrack)
        pitches, magnitudes = librosa.piptrack(y=y, sr=sr)
        # Get the mean pitch of all non-zero frequencies
        pitch_mean = np.mean(pitches[pitches > 0]) if np.any(pitches > 0) else 0.0
        
        # 2. Energy (Root Mean Square)
        energy = librosa.feature.rms(y=y)
        energy_mean = np.mean(energy)
        
        # 3. MFCC (Mel-Frequency Cepstral Coefficients)
        # Extracting 13 standard coefficients
        mfccs = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
        # Convert the mean of each coefficient across the time axis to a Python list
        mfcc_mean = np.mean(mfccs, axis=1).tolist()
        
        # 4. Zero Crossing Rate (ZCR)
        zcr = librosa.feature.zero_crossing_rate(y)
        zcr_mean = np.mean(zcr)
        
        # 5. Spectral Centroid (The 'center of mass' of the spectrum)
        spectral_centroid = librosa.feature.spectral_centroid(y=y, sr=sr)
        centroid_mean = np.mean(spectral_centroid)
        
        # 6. Speech Rate (Approximation via Onset/Beat Detection)
        # Count the number of detected syllables/beats and divide by audio duration
        onsets = librosa.onset.onset_detect(y=y, sr=sr, units='time')
        duration = librosa.get_duration(y=y, sr=sr)
        
        # Edge Case: Extremely short recordings or corrupted audio
        if duration < 1.0:
            return {
                "status": False,
                "error": "Audio too short for meaningful analysis. Minimum 1 second required."
            }
            
        if transcript_text is not None:
            if not transcript_text.strip():
                # If there's no spoken text (silence, unintelligible, noise), rate is 0
                speech_rate = 0.0
            else:
                # Estimate speech rate using word count (1 word ≈ 1.5 syllables on average)
                # This aligns with the Config.VOICE_SPEECH_RATE_THRESHOLD which expects syllables/sec
                word_count = len(transcript_text.split())
                speech_rate = (word_count * 1.5) / duration
        else:
            # Fallback to acoustic onset detection if Whisper was not used
            onsets = librosa.onset.onset_detect(y=y, sr=sr, units='time')
            speech_rate = len(onsets) / duration
            
        # Calculate Risk Score
        from config.settings import Config
        risk_score = Config.VOICE_BASE_SCORE
        
        # Edge Case: Silent recording
        if energy_mean < 0.001:
            # Complete silence might mean error, but we'll flag it high risk of disengagement or mic failure
            risk_score += Config.VOICE_INCREMENT
        elif energy_mean < Config.VOICE_ENERGY_THRESHOLD:
            risk_score += Config.VOICE_INCREMENT
            
        if speech_rate > 0 and speech_rate < Config.VOICE_SPEECH_RATE_THRESHOLD:
            risk_score += Config.VOICE_INCREMENT
            
        risk_score = min(risk_score, 100)

        # Wrap everything into pure Python floats to ensure JSON serialization compatibility in Flask
        return {
            "status": True,
            "risk_score": float(risk_score),
            "features": {
                "pitch_mean": float(pitch_mean),
                "energy_mean": float(energy_mean),
                "mfcc_mean_vector": [float(val) for val in mfcc_mean],
                "zero_crossing_rate": float(zcr_mean),
                "spectral_centroid": float(centroid_mean),
                "speech_rate": float(speech_rate),
                "duration_seconds": float(duration)
            }
        }
    except Exception as e:
        return {
            "status": False,
            "error": f"Voice analysis failed: {str(e)}"
        }
