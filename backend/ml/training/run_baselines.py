import os
import sys
import numpy as np
import pandas as pd
import json
import pickle
import random
import librosa
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score,
                             confusion_matrix, classification_report, roc_auc_score,
                             average_precision_score)
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.utils import to_categorical
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint
import tensorflow as tf
from statsmodels.stats.contingency_tables import mcnemar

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

def save_confusion_matrix_png(cm, labels_map, filename):
    plt.figure(figsize=(10, 8))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', xticklabels=labels_map, yticklabels=labels_map)
    plt.xlabel('Predicted')
    plt.ylabel('True')
    plt.title('Confusion Matrix')
    plt.tight_layout()
    plt.savefig(os.path.join(results_dir, filename))
    plt.close()

def save_probabilities(file_name, y_true, y_prob, y_pred, labels_map, sample_ids=None):
    if sample_ids is None:
        sample_ids = range(len(y_true))
    df_data = {'sample_id': sample_ids, 'true_class': [labels_map[y] for y in y_true], 'predicted_class': [labels_map[y] for y in y_pred]}
    for i, label in enumerate(labels_map):
        df_data[f'prob_{label}'] = y_prob[:, i]
    df = pd.DataFrame(df_data)
    df.to_csv(os.path.join(results_dir, file_name), index=False)

def eval_text_baseline():
    print("Running Text Baseline...")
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
    
    vectorizer = TfidfVectorizer(max_features=5000)
    X_train = vectorizer.fit_transform(train_texts)
    X_val = vectorizer.transform(val_texts)
    X_test = vectorizer.transform(test_texts)
    
    y_train = train_labels.values
    y_val = val_labels.values
    y_test = test_labels.values
    
    # Tune hyperparameters on val
    best_c = 1.0
    best_val_acc = 0.0
    best_model = None
    for c in [0.1, 1.0, 10.0]:
        model = LogisticRegression(C=c, max_iter=1000, random_state=seed)
        model.fit(X_train, y_train)
        y_val_pred = model.predict(X_val)
        val_acc = accuracy_score(y_val, y_val_pred)
        if val_acc > best_val_acc:
            best_val_acc = val_acc
            best_c = c
            best_model = model
            
    print(f"Text Baseline selected C={best_c} with Val Acc={best_val_acc:.4f}")
    
    y_prob = best_model.predict_proba(X_test)
    metrics = evaluate_model(y_test, y_prob, len(unique_labels), unique_labels)
    
    save_probabilities('text_baseline_predictions.csv', y_test, y_prob, metrics['y_pred'], unique_labels, test_texts.index)
    pd.DataFrame(metrics['cm'], index=unique_labels, columns=unique_labels).to_csv(os.path.join(results_dir, 'text_baseline_confusion_matrix.csv'))
    save_confusion_matrix_png(metrics['cm'], unique_labels, 'text_baseline_confusion_matrix.png')
    
    metrics_out = metrics.copy()
    metrics_out['cm'] = metrics_out['cm'].tolist()
    metrics_out.pop('y_pred')
    with open(os.path.join(results_dir, 'text_baseline_metrics.json'), 'w') as f:
        json.dump(metrics_out, f, indent=4)
        
    return metrics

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

def eval_voice_baseline():
    print("Running Voice Baseline...")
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
                    if parts[2] in emotion_mapping:
                        features = extract_features(file_path)
                        if features is not None:
                            data.append({
                                'features': features,
                                'label': emotion_mapping[parts[2]],
                                'actor': parts[6],
                                'file': file
                            })
                            
    unique_labels = sorted(list(set(emotion_mapping.values())))
    label_to_index = {label: idx for idx, label in enumerate(unique_labels)}
    
    train_actors = ['16','06','19','24','14','11','18','12','15','17','02','13','22','07','10','03']
    val_actors = ['23','05','20','08']
    test_actors = ['09','01','04','21']
    
    train_data = [d for d in data if d['actor'] in train_actors]
    val_data = [d for d in data if d['actor'] in val_actors]
    test_data = [d for d in data if d['actor'] in test_actors]
    
    X_train = np.array([d['features'] for d in train_data])
    y_train = np.array([label_to_index[d['label']] for d in train_data])
    X_val = np.array([d['features'] for d in val_data])
    y_val = np.array([label_to_index[d['label']] for d in val_data])
    X_test = np.array([d['features'] for d in test_data])
    y_test = np.array([label_to_index[d['label']] for d in test_data])
    
    scaler = StandardScaler()
    X_train = scaler.fit_transform(X_train)
    X_val = scaler.transform(X_val)
    X_test = scaler.transform(X_test)
    
    # Tune hyperparameters on val
    best_acc = 0
    best_model = None
    for n_est in [50, 100, 200]:
        for max_depth in [None, 10, 20]:
            model = RandomForestClassifier(n_estimators=n_est, max_depth=max_depth, random_state=seed)
            model.fit(X_train, y_train)
            val_acc = accuracy_score(y_val, model.predict(X_val))
            if val_acc > best_acc:
                best_acc = val_acc
                best_model = model
                
    print(f"Voice Baseline selected model with Val Acc={best_acc:.4f}")
    
    y_prob = best_model.predict_proba(X_test)
    metrics = evaluate_model(y_test, y_prob, len(unique_labels), unique_labels)
    
    save_probabilities('voice_baseline_predictions.csv', y_test, y_prob, metrics['y_pred'], unique_labels, [d['file'] for d in test_data])
    pd.DataFrame(metrics['cm'], index=unique_labels, columns=unique_labels).to_csv(os.path.join(results_dir, 'voice_baseline_confusion_matrix.csv'))
    save_confusion_matrix_png(metrics['cm'], unique_labels, 'voice_baseline_confusion_matrix.png')
    
    metrics_out = metrics.copy()
    metrics_out['cm'] = metrics_out['cm'].tolist()
    metrics_out.pop('y_pred')
    with open(os.path.join(results_dir, 'voice_baseline_metrics.json'), 'w') as f:
        json.dump(metrics_out, f, indent=4)
        
    return metrics

def eval_face_baseline():
    print("Running Face Baseline...")
    dataset_path = os.path.join(Config.BASE_DIR, '..', 'datasets', 'FER2013')
    train_dir = os.path.join(dataset_path, 'train')
    test_dir = os.path.join(dataset_path, 'test')
    
    train_datagen = ImageDataGenerator(rescale=1./255)
    test_datagen = ImageDataGenerator(rescale=1./255, validation_split=0.5)
    
    train_generator = train_datagen.flow_from_directory(
        train_dir, target_size=(48, 48), color_mode="grayscale", batch_size=64, class_mode='categorical', seed=seed
    )
    val_generator = test_datagen.flow_from_directory(
        test_dir, target_size=(48, 48), color_mode="grayscale", batch_size=64, class_mode='categorical', subset='training', seed=seed
    )
    test_generator = test_datagen.flow_from_directory(
        test_dir, target_size=(48, 48), color_mode="grayscale", batch_size=64, class_mode='categorical', subset='validation', seed=seed, shuffle=False
    )
    
    model = Sequential([
        Conv2D(32, (3, 3), activation='relu', input_shape=(48, 48, 1)),
        MaxPooling2D(pool_size=(2, 2)),
        Flatten(),
        Dense(64, activation='relu'),
        Dense(7, activation='softmax')
    ])
    model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])
    
    save_path = os.path.join(Config.MODELS_FOLDER, 'facial_baseline_model.h5')
    checkpoint = ModelCheckpoint(save_path, monitor='val_accuracy', save_best_only=True, mode='max')
    early_stopping = EarlyStopping(monitor='val_accuracy', patience=3, restore_best_weights=True)
    
    model.fit(
        train_generator, 
        validation_data=val_generator, 
        epochs=15, 
        callbacks=[checkpoint, early_stopping],
        verbose=1
    )
    
    y_prob = model.predict(test_generator)
    y_test = test_generator.classes
    labels_map = list(test_generator.class_indices.keys())
    
    metrics = evaluate_model(y_test, y_prob, len(labels_map), labels_map)
    
    save_probabilities('face_baseline_predictions.csv', y_test, y_prob, metrics['y_pred'], labels_map, test_generator.filenames)
    pd.DataFrame(metrics['cm'], index=labels_map, columns=labels_map).to_csv(os.path.join(results_dir, 'face_baseline_confusion_matrix.csv'))
    save_confusion_matrix_png(metrics['cm'], labels_map, 'face_baseline_confusion_matrix.png')
    
    metrics_out = metrics.copy()
    metrics_out['cm'] = metrics_out['cm'].tolist()
    metrics_out.pop('y_pred')
    with open(os.path.join(results_dir, 'face_baseline_metrics.json'), 'w') as f:
        json.dump(metrics_out, f, indent=4)
        
    return metrics

def perform_mcnemar_test(y_true, y_pred1, y_pred2):
    # Contingency table
    # [Both correct, M1 correct M2 wrong]
    # [M1 wrong M2 correct, Both wrong]
    a, b, c, d = 0, 0, 0, 0
    for t, p1, p2 in zip(y_true, y_pred1, y_pred2):
        if p1 == t and p2 == t:
            a += 1
        elif p1 == t and p2 != t:
            b += 1
        elif p1 != t and p2 == t:
            c += 1
        else:
            d += 1
            
    table = [[a, b], [c, d]]
    result = mcnemar(table, exact=False, correction=True)
    return result.statistic, result.pvalue, table

def generate_comparisons():
    print("Generating Comparisons...")
    
    comparisons = []
    stats_results = []
    
    modalities = ['text', 'voice', 'face']
    for mod in modalities:
        with open(os.path.join(results_dir, f'{mod}_final_metrics.json'), 'r') as f:
            proposed_metrics = json.load(f)
        with open(os.path.join(results_dir, f'{mod}_baseline_metrics.json'), 'r') as f:
            baseline_metrics = json.load(f)
            
        comparisons.append({
            'Modality': mod.upper(),
            'Model': 'Baseline',
            'Accuracy': baseline_metrics['accuracy'],
            'Macro Precision': baseline_metrics['macro_precision'],
            'Macro Recall': baseline_metrics['macro_recall'],
            'Macro F1': baseline_metrics['macro_f1'],
            'ROC-AUC': baseline_metrics['roc_auc'],
            'PR-AUC': baseline_metrics['pr_auc']
        })
        comparisons.append({
            'Modality': mod.upper(),
            'Model': 'Proposed',
            'Accuracy': proposed_metrics['accuracy'],
            'Macro Precision': proposed_metrics['macro_precision'],
            'Macro Recall': proposed_metrics['macro_recall'],
            'Macro F1': proposed_metrics['macro_f1'],
            'ROC-AUC': proposed_metrics['roc_auc'],
            'PR-AUC': proposed_metrics['pr_auc']
        })
        
        # Stat test
        try:
            prop_df = pd.read_csv(os.path.join(results_dir, f'{mod}_test_probabilities.csv'))
            base_df = pd.read_csv(os.path.join(results_dir, f'{mod}_baseline_predictions.csv'))
            
            # merge on sample_id to ensure exact matching
            merged = pd.merge(prop_df, base_df, on=['sample_id', 'true_class'], suffixes=('_prop', '_base'))
            
            stat, p, table = perform_mcnemar_test(
                merged['true_class'], 
                merged['predicted_class_base'], 
                merged['predicted_class_prop']
            )
            stats_results.append({
                'Modality': mod.upper(),
                'Test': "McNemar's Test (Continuity Correction)",
                'Statistic': stat,
                'p-value': p,
                'Interpretation': 'Statistically Significant Difference' if p < 0.05 else 'No Significant Difference'
            })
        except Exception as e:
            print(f"Error doing stats for {mod}: {e}")

    df_comp = pd.DataFrame(comparisons)
    df_comp.to_csv(os.path.join(Config.BASE_DIR, '..', 'baseline_comparison.csv'), index=False)
    
    with open(os.path.join(results_dir, 'statistical_tests.json'), 'w') as f:
        json.dump(stats_results, f, indent=4)
        
    print("All tasks completed.")

if __name__ == '__main__':
    eval_text_baseline()
    eval_voice_baseline()
    eval_face_baseline()
    generate_comparisons()
