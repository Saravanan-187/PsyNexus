import os
import sys
import numpy as np
import pandas as pd
import json
import pickle
import random
import librosa
from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score,
                             confusion_matrix, classification_report, roc_auc_score,
                             average_precision_score)
from sklearn.model_selection import train_test_split
from tensorflow.keras.preprocessing.text import Tokenizer
from tensorflow.keras.preprocessing.sequence import pad_sequences
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.utils import to_categorical
from tensorflow.keras.models import load_model
import tensorflow as tf

seed = 42
os.environ['PYTHONHASHSEED'] = str(seed)
random.seed(seed)
np.random.seed(seed)
tf.random.set_seed(seed)

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
from config.settings import Config

results_dir = os.path.join(os.path.dirname(__file__), 'evaluation_results')
os.makedirs(results_dir, exist_ok=True)

def compute_bootstrap_cis(y_true, y_pred, y_prob, num_classes, num_bootstraps=1000, seed=42):
    np.random.seed(seed)
    n = len(y_true)
    metrics = {'accuracy': [], 'macro_recall': [], 'macro_f1': [], 'roc_auc': [], 'pr_auc': []}
    y_true_1hot = to_categorical(y_true, num_classes=num_classes)
    
    for _ in range(num_bootstraps):
        indices = np.random.randint(0, n, n)
        y_t = y_true[indices]
        y_p = y_pred[indices]
        y_prob_b = y_prob[indices]
        y_t_1hot = y_true_1hot[indices]
        
        if len(np.unique(y_t)) < num_classes:
            continue
            
        metrics['accuracy'].append(accuracy_score(y_t, y_p))
        metrics['macro_recall'].append(recall_score(y_t, y_p, average='macro', zero_division=0))
        metrics['macro_f1'].append(f1_score(y_t, y_p, average='macro', zero_division=0))
        try:
            metrics['roc_auc'].append(roc_auc_score(y_t_1hot, y_prob_b, average='macro', multi_class='ovr'))
            metrics['pr_auc'].append(average_precision_score(y_t_1hot, y_prob_b, average='macro'))
        except ValueError:
            pass
            
    ci = {}
    for k, v in metrics.items():
        if len(v) > 0:
            ci[k] = (np.percentile(v, 2.5), np.percentile(v, 97.5))
        else:
            ci[k] = (None, None)
    return ci

def specificity_score(y_true, y_pred, num_classes):
    cm = confusion_matrix(y_true, y_pred, labels=range(num_classes))
    specs = []
    for i in range(num_classes):
        tn = np.sum(cm) - np.sum(cm[i, :]) - np.sum(cm[:, i]) + cm[i, i]
        fp = np.sum(cm[:, i]) - cm[i, i]
        if tn + fp == 0:
            specs.append(0.0)
        else:
            specs.append(tn / (tn + fp))
    return np.mean(specs)

def evaluate_model(y_true, y_prob, num_classes, labels_map):
    y_pred = np.argmax(y_prob, axis=1)
    y_true_1hot = to_categorical(y_true, num_classes=num_classes)
    
    acc = accuracy_score(y_true, y_pred)
    prec_macro = precision_score(y_true, y_pred, average='macro', zero_division=0)
    rec_macro = recall_score(y_true, y_pred, average='macro', zero_division=0)
    f1_macro = f1_score(y_true, y_pred, average='macro', zero_division=0)
    
    prec_weighted = precision_score(y_true, y_pred, average='weighted', zero_division=0)
    rec_weighted = recall_score(y_true, y_pred, average='weighted', zero_division=0)
    f1_weighted = f1_score(y_true, y_pred, average='weighted', zero_division=0)
    
    rec_classes = recall_score(y_true, y_pred, average=None, zero_division=0)
    bal_acc = np.mean(rec_classes)
    spec_macro = specificity_score(y_true, y_pred, num_classes)
    
    roc_auc = roc_auc_score(y_true_1hot, y_prob, average='macro', multi_class='ovr')
    pr_auc = average_precision_score(y_true_1hot, y_prob, average='macro')
    
    cis = compute_bootstrap_cis(y_true, y_pred, y_prob, num_classes)
    cm = confusion_matrix(y_true, y_pred, labels=range(num_classes))
    report = classification_report(y_true, y_pred, target_names=labels_map, output_dict=True, zero_division=0)
    
    return {
        'accuracy': acc,
        'macro_precision': prec_macro,
        'macro_recall': rec_macro,
        'macro_f1': f1_macro,
        'weighted_precision': prec_weighted,
        'weighted_recall': rec_weighted,
        'weighted_f1': f1_weighted,
        'balanced_accuracy': bal_acc,
        'macro_specificity': spec_macro,
        'roc_auc': roc_auc,
        'pr_auc': pr_auc,
        'cis': cis,
        'cm': cm,
        'report': report,
        'y_pred': y_pred
    }

def save_probabilities(file_name, y_true, y_prob, y_pred, labels_map, sample_ids=None):
    if sample_ids is None:
        sample_ids = range(len(y_true))
    df_data = {'sample_id': sample_ids, 'true_class': [labels_map[y] for y in y_true], 'predicted_class': [labels_map[y] for y in y_pred]}
    for i, label in enumerate(labels_map):
        df_data[f'prob_{label}'] = y_prob[:, i]
    df = pd.DataFrame(df_data)
    df.to_csv(os.path.join(results_dir, file_name), index=False)

def eval_text():
    print("Evaluating Text Model...")
    dataset_path = os.path.join(Config.BASE_DIR, '..', 'datasets', 'Sentiment_Analysis_for_Mental_Health', 'Combined Data.csv')
    df = pd.read_csv(dataset_path)
    import re
    df['clean_text'] = df['statement'].apply(lambda x: re.sub(r'[^a-zA-Z\s]', '', str(x).lower()))
    df = df[df['clean_text'].str.strip() != '']
    valid_labels = ['Normal', 'Depression', 'Suicidal', 'Anxiety', 'Bipolar', 'Stress', 'Personality disorder']
    df = df[df['status'].isin(valid_labels)]
    
    unique_labels = sorted(df['status'].unique())
    label_to_index = {label: idx for idx, label in enumerate(unique_labels)}
    df['label'] = df['status'].map(label_to_index)
    
    train_texts, temp_texts, train_labels, temp_labels = train_test_split(
        df['clean_text'], df['label'], test_size=0.30, random_state=42, stratify=df['label']
    )
    val_texts, test_texts, val_labels, test_labels = train_test_split(
        temp_texts, temp_labels, test_size=0.50, random_state=42, stratify=temp_labels
    )
    
    print(f"Text test size: {len(test_texts)}")
    with open(os.path.join(Config.MODELS_FOLDER, 'text_tokenizer.pickle'), 'rb') as handle:
        tokenizer = pickle.load(handle)
        
    X_test = pad_sequences(tokenizer.texts_to_sequences(test_texts), maxlen=100)
    y_test = test_labels.values
    
    model = load_model(os.path.join(Config.MODELS_FOLDER, 'text_sentiment_model.h5'))
    y_prob = model.predict(X_test)
    
    metrics = evaluate_model(y_test, y_prob, len(unique_labels), unique_labels)
    save_probabilities('text_test_probabilities.csv', y_test, y_prob, metrics['y_pred'], unique_labels, test_texts.index)
    
    metrics_out = metrics.copy()
    metrics_out['cm'] = metrics_out['cm'].tolist()
    metrics_out.pop('y_pred')
    with open(os.path.join(results_dir, 'text_final_metrics.json'), 'w') as f:
        json.dump(metrics_out, f, indent=4)

def extract_features(file_path):
    try:
        y, sr = librosa.load(file_path, sr=22050)
        mfccs = np.mean(librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13), axis=1)
        rmse = np.mean(librosa.feature.rms(y=y))
        zcr = np.mean(librosa.feature.zero_crossing_rate(y))
        spectral_centroid = np.mean(librosa.feature.spectral_centroid(y=y, sr=sr))
        return np.hstack((mfccs, rmse, zcr, spectral_centroid))
    except:
        return None

def eval_voice():
    print("Evaluating Voice Model...")
    dataset_dir = os.path.join(Config.BASE_DIR, '..', 'datasets', 'RAVDESS')
    emotion_mapping = {'01': 'Neutral', '02': 'Calm', '03': 'Happy', '04': 'Sad', 
                       '05': 'Angry', '06': 'Fearful', '07': 'Disgust', '08': 'Surprised'}
    data = []
    for root, dirs, files in os.walk(dataset_dir):
        if 'audio_speech_actors_01-24' in root: continue
        for file in files:
            if file.endswith('.wav'):
                file_path = os.path.join(root, file)
                parts = file.replace('.wav', '').split('-')
                if len(parts) == 7:
                    if parts[2] in emotion_mapping and parts[6] in ['01', '04', '09', '21']:
                        features = extract_features(file_path)
                        if features is not None:
                            data.append({
                                'features': features,
                                'label': emotion_mapping[parts[2]],
                                'actor': parts[6],
                                'file': file
                            })
                            
    print(f"Voice test size: {len(data)}")
    unique_labels = sorted(list(set(emotion_mapping.values())))
    label_to_index = {label: idx for idx, label in enumerate(unique_labels)}
    
    X_test = np.array([d['features'] for d in data])
    y_test = np.array([label_to_index[d['label']] for d in data])
    
    with open(os.path.join(Config.MODELS_FOLDER, 'voice_scaler.pkl'), 'rb') as f:
        scaler = pickle.load(f)
    X_test_scaled = scaler.transform(X_test)
    
    model = load_model(os.path.join(Config.MODELS_FOLDER, 'voice_emotion_model.h5'))
    y_prob = model.predict(X_test_scaled)
    
    metrics = evaluate_model(y_test, y_prob, len(unique_labels), unique_labels)
    save_probabilities('voice_test_probabilities.csv', y_test, y_prob, metrics['y_pred'], unique_labels, [d['file'] for d in data])
    
    metrics_out = metrics.copy()
    metrics_out['cm'] = metrics_out['cm'].tolist()
    metrics_out.pop('y_pred')
    with open(os.path.join(results_dir, 'voice_final_metrics.json'), 'w') as f:
        json.dump(metrics_out, f, indent=4)

def eval_face():
    print("Evaluating Face Model...")
    dataset_path = os.path.join(Config.BASE_DIR, '..', 'datasets', 'FER2013')
    test_dir = os.path.join(dataset_path, 'test')
    test_datagen = ImageDataGenerator(rescale=1./255, validation_split=0.5)
    test_generator = test_datagen.flow_from_directory(
        test_dir, target_size=(48, 48), color_mode="grayscale", batch_size=64, class_mode='categorical', subset='validation', seed=seed, shuffle=False
    )
    
    print(f"Face test size: {test_generator.samples}")
    model = load_model(os.path.join(Config.MODELS_FOLDER, 'facial_emotion_model.h5'))
    y_prob = model.predict(test_generator)
    y_test = test_generator.classes
    
    labels_map = list(test_generator.class_indices.keys())
    
    metrics = evaluate_model(y_test, y_prob, len(labels_map), labels_map)
    save_probabilities('face_test_probabilities.csv', y_test, y_prob, metrics['y_pred'], labels_map, test_generator.filenames)
    
    metrics_out = metrics.copy()
    metrics_out['cm'] = metrics_out['cm'].tolist()
    metrics_out.pop('y_pred')
    with open(os.path.join(results_dir, 'face_final_metrics.json'), 'w') as f:
        json.dump(metrics_out, f, indent=4)

if __name__ == '__main__':
    eval_text()
    eval_voice()
    eval_face()
