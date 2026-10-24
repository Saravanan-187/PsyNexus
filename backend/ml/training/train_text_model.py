import os
import pandas as pd
import numpy as np
import re
import json
import pickle
import random
import tensorflow as tf
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix, classification_report
from tensorflow.keras.preprocessing.text import Tokenizer
from tensorflow.keras.preprocessing.sequence import pad_sequences
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Embedding, LSTM, Dense, Dropout
from tensorflow.keras.callbacks import ModelCheckpoint, EarlyStopping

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

def load_and_clean_data(csv_path):
    print(f"Loading text dataset from {csv_path}...")
    df = pd.read_csv(csv_path)
    
    initial_count = len(df)
    
    print("Cleaning text data...")
    # Keep the current text cleaning logic: lowercase, remove non-alphabetic characters
    df['clean_text'] = df['statement'].apply(lambda x: re.sub(r'[^a-zA-Z\s]', '', str(x).lower()))
    
    # Remove rows where statement is null or empty AFTER cleaning
    df = df[df['clean_text'].str.strip() != '']
    
    final_count = len(df)
    print(f"Initial samples: {initial_count}, Usable samples after cleaning: {final_count}")
    
    return df

def main():
    dataset_path = os.path.join(Config.BASE_DIR, '..', 'datasets', 'Sentiment_Analysis_for_Mental_Health', 'Combined Data.csv')
    df = load_and_clean_data(dataset_path)
    
    # Preserve exact seven labels
    valid_labels = ['Normal', 'Depression', 'Suicidal', 'Anxiety', 'Bipolar', 'Stress', 'Personality disorder']
    df = df[df['status'].isin(valid_labels)]
    
    print(f"Usable samples with valid labels: {len(df)}")
    print("Class distribution:")
    print(df['status'].value_counts())
    
    # Create Label Mapping
    unique_labels = sorted(df['status'].unique())
    label_to_index = {label: idx for idx, label in enumerate(unique_labels)}
    df['label'] = df['status'].map(label_to_index)
    
    # Save label mapping
    label_map_path = os.path.join(Config.MODELS_FOLDER, 'text_label_mapping.json')
    with open(label_map_path, 'w') as f:
        json.dump(label_to_index, f)
    
    # Train/Val/Test Split (70/15/15)
    train_texts, temp_texts, train_labels, temp_labels = train_test_split(
        df['clean_text'], df['label'], test_size=0.30, random_state=42, stratify=df['label']
    )
    val_texts, test_texts, val_labels, test_labels = train_test_split(
        temp_texts, temp_labels, test_size=0.50, random_state=42, stratify=temp_labels
    )
    
    print(f"Train/Val/Test counts: {len(train_texts)} / {len(val_texts)} / {len(test_texts)}")
    
    # Tokenizer fit ONLY on training text
    tokenizer = Tokenizer(num_words=5000)
    tokenizer.fit_on_texts(train_texts)
    
    # Save tokenizer
    tokenizer_path = os.path.join(Config.MODELS_FOLDER, 'text_tokenizer.pickle')
    with open(tokenizer_path, 'wb') as handle:
        pickle.dump(tokenizer, handle, protocol=pickle.HIGHEST_PROTOCOL)
        
    X_train = pad_sequences(tokenizer.texts_to_sequences(train_texts), maxlen=100)
    X_val = pad_sequences(tokenizer.texts_to_sequences(val_texts), maxlen=100)
    X_test = pad_sequences(tokenizer.texts_to_sequences(test_texts), maxlen=100)
    
    num_classes = len(unique_labels)
    y_train = pd.get_dummies(train_labels).values
    y_val = pd.get_dummies(val_labels).values
    y_test = pd.get_dummies(test_labels).values
    
    # Build Model
    model = Sequential([
        Embedding(input_dim=5000, output_dim=64, input_length=100),
        LSTM(64, return_sequences=True),
        Dropout(0.2),
        LSTM(32),
        Dense(32, activation='relu'),
        Dense(num_classes, activation='softmax')
    ])
    model.compile(loss='categorical_crossentropy', optimizer='adam', metrics=['accuracy'])
    
    # Checkpointing and Early Stopping
    save_path = os.path.join(Config.MODELS_FOLDER, 'text_sentiment_model.h5')
    checkpoint = ModelCheckpoint(save_path, monitor='val_accuracy', save_best_only=True, mode='max')
    
    print("Training the text sentiment model...")
    history = model.fit(
        X_train, y_train, 
        epochs=3, 
        batch_size=32, 
        validation_data=(X_val, y_val), 
        callbacks=[checkpoint],
        verbose=1
    )
    
    # Evaluate ONLY on test set
    print("Evaluating model on TEST set...")
    # Load best model
    model.load_weights(save_path)
    
    y_pred_probs = model.predict(X_test)
    y_pred = np.argmax(y_pred_probs, axis=1)
    y_true = np.argmax(y_test, axis=1)
    
    acc = accuracy_score(y_true, y_pred)
    prec_macro = precision_score(y_true, y_pred, average='macro')
    rec_macro = recall_score(y_true, y_pred, average='macro')
    f1_macro = f1_score(y_true, y_pred, average='macro')
    
    print(f"Test Accuracy: {acc*100:.2f}%")
    print(f"Macro Precision: {prec_macro:.4f}")
    print(f"Macro Recall: {rec_macro:.4f}")
    print(f"Macro F1: {f1_macro:.4f}")
    
    cm = confusion_matrix(y_true, y_pred)
    
    # Save Metrics
    metrics = {
        "seeds": {"python": seed, "numpy": seed, "tensorflow": seed},
        "samples": {"usable": len(df), "train": len(X_train), "val": len(X_val), "test": len(X_test)},
        "class_distribution": df['status'].value_counts().to_dict(),
        "architecture": "Embedding(5000, 64) -> LSTM(64) -> Dropout(0.2) -> LSTM(32) -> Dense(32, ReLU) -> Dense(7, Softmax)",
        "training_history": history.history,
        "test_metrics": {
            "accuracy": acc,
            "macro_precision": prec_macro,
            "macro_recall": rec_macro,
            "macro_f1": f1_macro
        },
        "classification_report": classification_report(y_true, y_pred, target_names=unique_labels, output_dict=True)
    }
    
    with open(os.path.join(results_dir, 'text_metrics.json'), 'w') as f:
        json.dump(metrics, f, indent=4)
        
    pd.DataFrame(cm, index=unique_labels, columns=unique_labels).to_csv(os.path.join(results_dir, 'text_confusion_matrix.csv'))
    
    # Save test predictions and true labels
    predictions_df = pd.DataFrame({
        "true_label": y_true,
        "predicted_label": y_pred
    })
    predictions_df.to_csv(os.path.join(results_dir, 'text_test_predictions.csv'), index=False)
    
    print("Files created:")
    print("- " + tokenizer_path)
    print("- " + label_map_path)
    print("- " + save_path)
    print("- " + os.path.join(results_dir, 'text_metrics.json'))
    print("- " + os.path.join(results_dir, 'text_confusion_matrix.csv'))
    print("- " + os.path.join(results_dir, 'text_test_predictions.csv'))

if __name__ == '__main__':
    main()
