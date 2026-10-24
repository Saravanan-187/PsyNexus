import os
import sys
import numpy as np
import warnings
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.speech_service import get_whisper_model
from services.voice_service import analyze_voice_features
import librosa
from gtts import gTTS
import soundfile as sf

warnings.filterwarnings("ignore")

TEST_DIR = os.path.join(os.path.dirname(__file__), "synthetic_voice_test_files")
os.makedirs(TEST_DIR, exist_ok=True)

cases = [
    {"id": "normal_speech", "text": "I am feeling quite okay today, but sometimes I worry about the future. I just wanted to talk about it.", "stretch": 1.0, "expected_category": "Normal"},
    {"id": "slow_speech", "text": "I am so tired. Every day is a struggle. I don't know what to do anymore.", "stretch": 0.6, "expected_category": "Slow"},
    {"id": "fast_speech", "text": "I can't stop thinking about everything I have to do and it's making me so anxious I can barely breathe right now I just need help.", "stretch": 1.6, "expected_category": "Fast"},
    {"id": "short_valid_2_word", "text": "I'm okay.", "stretch": 1.0, "expected_category": "Short Normal"},
    {"id": "short_valid_5_word", "text": "Yes, I am feeling fine.", "stretch": 1.0, "expected_category": "Short Normal"},
    {"id": "short_slow_3_word", "text": "I am tired.", "stretch": 0.5, "expected_category": "Short Slow"},
    {"id": "long_speech", "text": "This is a much longer recording to simulate someone talking for a while about their day. It's been pretty busy, and I've been feeling stressed, but I'm managing. I hope things get better soon.", "stretch": 1.0, "expected_category": "Normal"},
]

def generate_gtts_file(filename, text, stretch_rate):
    filepath = os.path.join(TEST_DIR, filename)
    mp3_path = filepath.replace(".wav", ".mp3")
    
    tts = gTTS(text, lang='en', slow=False)
    tts.save(mp3_path)
    
    # Load and convert to WAV + apply time stretch
    y, sr = librosa.load(mp3_path, sr=22050)
    if stretch_rate != 1.0:
        y = librosa.effects.time_stretch(y, rate=stretch_rate)
        
    sf.write(filepath, y, sr)
    os.remove(mp3_path)
    return filepath

def add_noise(filepath, output_path):
    y, sr = librosa.load(filepath, sr=22050)
    noise = np.random.randn(len(y)) * 0.05
    y_noisy = y + noise
    sf.write(output_path, y_noisy, sr)
    return output_path

def run_tests():
    print("Generating TTS recordings...", flush=True)
    test_files = []
    for c in cases:
        fp = generate_gtts_file(f"{c['id']}.wav", c['text'], c['stretch'])
        test_files.append({"id": c["id"], "path": fp, "expected": c["expected_category"]})
        
    # Generate noisy normal speech
    noisy_fp = add_noise(os.path.join(TEST_DIR, "normal_speech.wav"), os.path.join(TEST_DIR, "noisy_speech.wav"))
    test_files.append({"id": "noisy_speech", "path": noisy_fp, "expected": "Normal"})
    
    print("\n--- RUNNING SYNTHETIC SPEECH VALIDATION (WHISPER + LIBROSA PIPELINE) ---", flush=True)
    whisper_model = get_whisper_model()
    
    for tf in test_files:
        print(f"\nProcessing: {tf['id']} (Expected: {tf['expected']})", flush=True)
        
        # 1. Whisper Transcription
        try:
            audio_array, _ = librosa.load(tf["path"], sr=16000, mono=True)
            w_res = whisper_model.transcribe(audio_array)
            transcript = w_res["text"].strip()
            print(f"  Transcript: '{transcript}'", flush=True)
        except Exception as e:
            print(f"  [WHISPER FAILED] {e}", flush=True)
            transcript = ""
            
        # 2. Analyze Features
        try:
            v_res = analyze_voice_features(tf["path"], transcript_text=transcript)
            if v_res.get("status"):
                f = v_res["features"]
                actual_words = len(transcript.split())
                print(f"  Duration: {f['duration_seconds']:.2f}s | Word Count: {actual_words}", flush=True)
                print(f"  Estimated Speech Rate: {f['speech_rate']:.2f} syl/s", flush=True)
                print(f"  Energy (RMS): {f['energy_mean']:.4f}", flush=True)
                print(f"  Final S_voice: {v_res['risk_score']}", flush=True)
            else:
                print(f"  [VOICE PIPELINE REJECTED] {v_res.get('error')}", flush=True)
        except Exception as e:
            print(f"  [VOICE PIPELINE ERROR] {e}", flush=True)

if __name__ == "__main__":
    run_tests()
