import os
import sys
import numpy as np
import soundfile as sf
import warnings
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.voice_service import analyze_voice_features

# Ignore librosa warnings for testing
warnings.filterwarnings("ignore")

TEST_DIR = os.path.join(os.path.dirname(__file__), "voice_test_files")
os.makedirs(TEST_DIR, exist_ok=True)

def generate_tone(duration, frequency=440, sr=22050, noise_level=0.0):
    t = np.linspace(0, duration, int(sr * duration), endpoint=False)
    audio = 0.5 * np.sin(2 * np.pi * frequency * t)
    if noise_level > 0:
        audio += noise_level * np.random.randn(len(t))
    return audio

def generate_pulsed_speech(duration, pulses_per_sec, sr=22050, noise_level=0.01):
    t = np.linspace(0, duration, int(sr * duration), endpoint=False)
    # Base noise
    audio = noise_level * np.random.randn(len(t))
    # Add pulses (simulating syllables)
    pulse_interval = int(sr / pulses_per_sec) if pulses_per_sec > 0 else len(t) + 1
    for i in range(0, len(t), pulse_interval):
        end = min(i + int(sr*0.1), len(t))
        audio[i:end] += 0.5 * np.sin(2 * np.pi * 300 * np.linspace(0, 0.1, end-i))
    return audio

def create_test_files():
    files = {}
    
    # 1. Normal Speech (approx 4 syllables/sec)
    f_normal = os.path.join(TEST_DIR, "normal.wav")
    sf.write(f_normal, generate_pulsed_speech(5.0, pulses_per_sec=4), 22050)
    files["normal_speech"] = {"path": f_normal, "transcript": "Hello I am speaking at a very normal and average pace today."} # 12 words / 5s = 2.4 w/s -> 3.6 syl/s
    
    # 2. Slow Speech (approx 1.5 syllables/sec)
    f_slow = os.path.join(TEST_DIR, "slow.wav")
    sf.write(f_slow, generate_pulsed_speech(10.0, pulses_per_sec=1.5), 22050)
    files["slow_speech"] = {"path": f_slow, "transcript": "I am feeling very tired today."} # 6 words / 10s = 0.6 w/s -> 0.9 syl/s
    
    # 3. Fast Speech (approx 6 syllables/sec)
    f_fast = os.path.join(TEST_DIR, "fast.wav")
    sf.write(f_fast, generate_pulsed_speech(3.0, pulses_per_sec=6), 22050)
    files["fast_speech"] = {"path": f_fast, "transcript": "IamspeakingextremelyfastbecauseIamanxiousandIcantstop!"} # 1 word (no spaces) or 10 words. Let's say 10 words.
    files["fast_speech"]["transcript"] = "I am speaking extremely fast because I am anxious and I can not stop!" # 14 words / 3s = 4.6 w/s -> 7.0 syl/s
    
    # 4. Silence
    f_silent = os.path.join(TEST_DIR, "silent.wav")
    sf.write(f_silent, np.zeros(5 * 22050), 22050)
    files["silence"] = {"path": f_silent, "transcript": ""}
    
    # 5. Near-Silence
    f_nearsilent = os.path.join(TEST_DIR, "nearsilent.wav")
    sf.write(f_nearsilent, np.random.randn(5 * 22050) * 0.0001, 22050)
    files["near_silence"] = {"path": f_nearsilent, "transcript": ""}
    
    # 6. Very short audio
    f_short = os.path.join(TEST_DIR, "short.wav")
    sf.write(f_short, generate_pulsed_speech(0.5, pulses_per_sec=2), 22050)
    files["very_short"] = {"path": f_short, "transcript": "Hi"}
    
    # 7. Long audio
    f_long = os.path.join(TEST_DIR, "long.wav")
    sf.write(f_long, generate_pulsed_speech(20.0, pulses_per_sec=3), 22050)
    files["long_audio"] = {"path": f_long, "transcript": "This is a much longer audio clip just to test how the system handles sustained talking over twenty seconds."}
    
    # 8. Background Noise (Loud, but no words)
    f_noise = os.path.join(TEST_DIR, "noise.wav")
    sf.write(f_noise, np.random.randn(5 * 22050) * 0.5, 22050)
    files["background_noise"] = {"path": f_noise, "transcript": ""}
    
    # 9. Corrupted audio (Not a valid wav file)
    f_corrupted = os.path.join(TEST_DIR, "corrupted.wav")
    with open(f_corrupted, "w") as f:
        f.write("This is not a real audio file")
    files["corrupted"] = {"path": f_corrupted, "transcript": "I am speaking"}
    
    # 10. Missing audio
    files["missing_audio"] = {"path": "does_not_exist.wav", "transcript": ""}
    
    # 11. Speech with transcription errors (missing transcript despite speech)
    f_trans_err = os.path.join(TEST_DIR, "trans_err.wav")
    sf.write(f_trans_err, generate_pulsed_speech(5.0, pulses_per_sec=4), 22050)
    files["transcription_error"] = {"path": f_trans_err, "transcript": ""} # We pretend whisper failed to transcribe
    
    return files

def run_tests():
    print("Generating synthetic test cases...")
    test_cases = create_test_files()
    
    print("\n--- RUNNING VOICE ROBUSTNESS TESTS (CURRENT PIPELINE) ---")
    for name, data in test_cases.items():
        print(f"\nTesting: {name}")
        # Note: We simulate the 'before' state by NOT passing transcript_text if it's not supported yet
        try:
            # We'll try to pass transcript_text to see if the new logic is in place.
            # If not, it will ignore it (if we haven't updated the function signature).
            import inspect
            sig = inspect.signature(analyze_voice_features)
            if 'transcript_text' in sig.parameters:
                res = analyze_voice_features(data["path"], transcript_text=data["transcript"])
            else:
                res = analyze_voice_features(data["path"])
            
            if res.get("status"):
                print(f"  [SUCCESS] S_voice: {res['risk_score']}")
                f = res["features"]
                print(f"  Energy: {f['energy_mean']:.4f} | Speech Rate: {f['speech_rate']:.4f} | Duration: {f['duration_seconds']}s")
            else:
                print(f"  [FAILED/HANDLED] {res.get('error')}")
        except Exception as e:
            print(f"  [CRASH] {str(e)}")

if __name__ == "__main__":
    run_tests()
