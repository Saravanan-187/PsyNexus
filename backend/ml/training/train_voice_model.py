import os
import glob
import numpy as np
import librosa
import random
import json
import pickle
import pandas as pd
import tensorflow as tf
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix, classification_report
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Dropout
from tensorflow.keras.utils import to_categorical
from tensorflow.keras.callbacks import ModelCheckpoint

# Ensure reproducibility
seed = 42
os.environ['PYTHONHASHSEED'] = str(seed)
random.seed(seed)
np.random.seed(seed)
tf.random.set_seed(seed)

import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
from config.settings import Config

os.makedirs(Config.MODELS_FOLDER, exist_ok=True)
results_dir = os.path.join(os.path.dirname(__file__), 'evaluation_results')
os.makedirs(results_dir, exist_ok=True)

def extract_features(file_path):
    try:
        y, sr = librosa.load(file_path, sr=22050)
        mfccs = np.mean(librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13), axis=1)
        rmse = np.mean(librosa.feature.rms(y=y))
        zcr = np.mean(librosa.feature.zero_crossing_rate(y))
        spectral_centroid = np.mean(librosa.feature.spectral_centroid(y=y, sr=sr))
        return np.hstack((mfccs, rmse, zcr, spectral_centroid))
    except Exception as e:
        print(f"Error processing {file_path}: {e}")
        return None

def load_dataset(dataset_dir):
    print(f"Scanning for RAVDESS audio datasets in {dataset_dir}...")
    
    # Map to specific emotions
    emotion_mapping = {'01': 'Neutral', '02': 'Calm', '03': 'Happy', '04': 'Sad', 
                       '05': 'Angry', '06': 'Fearful', '07': 'Disgust', '08': 'Surprised'}
    
    data = []
    duplicate_count = 0
    unique_count = 0
    
    for root, dirs, files in os.walk(dataset_dir):
        # Prevent loading duplicates from nested archive folder
        if 'audio_speech_actors_01-24' in root:
            duplicate_count += len([f for f in files if f.endswith('.wav')])
            continue
        
        for file in files:
            if file.endswith('.wav'):
                file_path = os.path.join(root, file)
                parts = file.replace('.wav', '').split('-')
                if len(parts) == 7:
                    emotion = parts[2]
                    actor = parts[6]
                    if emotion in emotion_mapping:
                        features = extract_features(file_path)
                        if features is not None:
                            unique_count += 1
                            data.append({
                                'features': features,
                                'label': emotion_mapping[emotion],
                                'actor': actor
                            })
                            
    print(f"Unique source files loaded: {unique_count}")
    print(f"Duplicate files excluded: {duplicate_count}")
    return data, emotion_mapping

def main():
    dataset_path = os.path.join(Config.BASE_DIR, '..', 'datasets', 'RAVDESS')
    data, raw_mapping = load_dataset(dataset_path)
    
    unique_labels = sorted(list(set([d['label'] for d in data])))
    label_to_index = {label: idx for idx, label in enumerate(unique_labels)}
    
    # Save label mapping
    label_map_path = os.path.join(Config.MODELS_FOLDER, 'voice_label_mapping.json')
    with open(label_map_path, 'w') as f:
        json.dump(label_to_index, f)
        
    actors = sorted(list(set([d['actor'] for d in data])))
    print(f"Found {len(actors)} actors.")
    
    # Shuffle and split actors deterministically
    random.Random(seed).shuffle(actors)
    train_actors = actors[:16]
    val_actors = actors[16:20]
    test_actors = actors[20:24]
    
    print(f"Train Actors: {train_actors}")
    print(f"Val Actors: {val_actors}")
    print(f"Test Actors: {test_actors}")
    
    train_data = [d for d in data if d['actor'] in train_actors]
    val_data = [d for d in data if d['actor'] in val_actors]
    test_data = [d for d in data if d['actor'] in test_actors]
    
    print(f"Train/Val/Test samples: {len(train_data)} / {len(val_data)} / {len(test_data)}")
    
    X_train = np.array([d['features'] for d in train_data])
    y_train = np.array([label_to_index[d['label']] for d in train_data])
    X_val = np.array([d['features'] for d in val_data])
    y_val = np.array([label_to_index[d['label']] for d in val_data])
    X_test = np.array([d['features'] for d in test_data])
    y_test = np.array([label_to_index[d['label']] for d in test_data])
    
    print("Normalizing features using StandardScaler fit on TRAIN data...")
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_val_scaled = scaler.transform(X_val)
    X_test_scaled = scaler.transform(X_test)
    
    # Save Scaler
    scaler_path = os.path.join(Config.MODELS_FOLDER, 'voice_scaler.pkl')
    with open(scaler_path, 'wb') as f:
        pickle.dump(scaler, f)
    
    num_classes = len(unique_labels)
    y_train_cat = to_categorical(y_train, num_classes=num_classes)
    y_val_cat = to_categorical(y_val, num_classes=num_classes)
    y_test_cat = to_categorical(y_test, num_classes=num_classes)
    
    # Build Model
    model = Sequential([
        Dense(128, input_shape=(X_train_scaled.shape[1],), activation='relu'),
        Dropout(0.3),
        Dense(64, activation='relu'),
        Dropout(0.3),
        Dense(num_classes, activation='softmax')
    ])
    model.compile(loss='categorical_crossentropy', optimizer='adam', metrics=['accuracy'])
    
    save_path = os.path.join(Config.MODELS_FOLDER, 'voice_emotion_model.h5')
    checkpoint = ModelCheckpoint(save_path, monitor='val_accuracy', save_best_only=True, mode='max')
    
    print("Training voice emotion model...")
    history = model.fit(
        X_train_scaled, y_train_cat, 
        epochs=5, 
        batch_size=16, 
        validation_data=(X_val_scaled, y_val_cat), 
        callbacks=[checkpoint],
        verbose=1
    )
    
    # Evaluate ONLY on test set
    print("Evaluating model on TEST set...")
    model.load_weights(save_path)
    
    y_pred_probs = model.predict(X_test_scaled)
    y_pred = np.argmax(y_pred_probs, axis=1)
    
    acc = accuracy_score(y_test, y_pred)
    prec_macro = precision_score(y_test, y_pred, average='macro', zero_division=0)
    rec_macro = recall_score(y_test, y_pred, average='macro', zero_division=0)
    f1_macro = f1_score(y_test, y_pred, average='macro', zero_division=0)
    
    print(f"Test Accuracy: {acc*100:.2f}%")
    print(f"Macro Precision: {prec_macro:.4f}")
    print(f"Macro Recall: {rec_macro:.4f}")
    print(f"Macro F1: {f1_macro:.4f}")
    
    cm = confusion_matrix(y_test, y_pred)
    
    # Save Metrics
    metrics = {
        "seeds": {"python": seed, "numpy": seed, "tensorflow": seed},
        "actor_splits": {
            "train": train_actors,
            "val": val_actors,
            "test": test_actors
        },
        "samples": {"train": len(X_train), "val": len(X_val), "test": len(X_test)},
        "architecture": "Dense(128, ReLU) -> Dropout(0.3) -> Dense(64, ReLU) -> Dropout(0.3) -> Dense(8, Softmax)",
        "test_metrics": {
            "accuracy": acc,
            "macro_precision": prec_macro,
            "macro_recall": rec_macro,
            "macro_f1": f1_macro
        },
        "classification_report": classification_report(y_test, y_pred, target_names=unique_labels, output_dict=True, zero_division=0)
    }
    
    with open(os.path.join(results_dir, 'voice_metrics.json'), 'w') as f:
        json.dump(metrics, f, indent=4)
        
    pd.DataFrame(cm, index=unique_labels, columns=unique_labels).to_csv(os.path.join(results_dir, 'voice_confusion_matrix.csv'))
    
    predictions_df = pd.DataFrame({
        "true_label": y_test,
        "predicted_label": y_pred
    })
    predictions_df.to_csv(os.path.join(results_dir, 'voice_test_predictions.csv'), index=False)
    
    print("Files created:")
    print("- " + label_map_path)
    print("- " + scaler_path)
    print("- " + save_path)
    print("- " + os.path.join(results_dir, 'voice_metrics.json'))
    print("- " + os.path.join(results_dir, 'voice_confusion_matrix.csv'))
    print("- " + os.path.join(results_dir, 'voice_test_predictions.csv'))

if __name__ == '__main__':
    main()
