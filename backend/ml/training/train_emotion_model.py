import os
import numpy as np
import random
import json
import pandas as pd
import tensorflow as tf
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix, classification_report
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense, Dropout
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

def build_cnn_model(input_shape, num_classes):
    print("Building Convolutional Neural Network (CNN) architecture...")
    model = Sequential([
        Conv2D(32, (3, 3), activation='relu', input_shape=input_shape),
        MaxPooling2D(pool_size=(2, 2)),
        Conv2D(64, (3, 3), activation='relu'),
        MaxPooling2D(pool_size=(2, 2)),
        Conv2D(128, (3, 3), activation='relu'),
        MaxPooling2D(pool_size=(2, 2)),
        Flatten(),
        Dense(128, activation='relu'),
        Dropout(0.5),
        Dense(num_classes, activation='softmax')
    ])
    model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])
    return model

def main():
    dataset_path = os.path.join(Config.BASE_DIR, '..', 'datasets', 'FER2013')
    
    train_dir = os.path.join(dataset_path, 'train')
    test_dir = os.path.join(dataset_path, 'test') # Contains 7178 images
    
    # Training Augmentation
    train_datagen = ImageDataGenerator(
        rescale=1./255, 
        rotation_range=15, 
        width_shift_range=0.1, 
        height_shift_range=0.1,
        horizontal_flip=True
    )
    
    # Validation/Test no augmentation, split 50/50
    test_datagen = ImageDataGenerator(rescale=1./255, validation_split=0.5)
    
    print("Loading training data...")
    train_generator = train_datagen.flow_from_directory(
        train_dir, target_size=(48, 48), color_mode="grayscale", batch_size=64, class_mode='categorical', seed=seed
    )
    
    print("Loading validation data (50% of test directory)...")
    val_generator = test_datagen.flow_from_directory(
        test_dir, target_size=(48, 48), color_mode="grayscale", batch_size=64, class_mode='categorical', subset='training', seed=seed
    )
    
    print("Loading test data (50% of test directory)...")
    test_generator = test_datagen.flow_from_directory(
        test_dir, target_size=(48, 48), color_mode="grayscale", batch_size=64, class_mode='categorical', subset='validation', seed=seed, shuffle=False
    )
    
    print(f"Train samples: {train_generator.samples}")
    print(f"Val samples: {val_generator.samples}")
    print(f"Test samples: {test_generator.samples}")
    
    model = build_cnn_model((48, 48, 1), train_generator.num_classes)
    
    save_path = os.path.join(Config.MODELS_FOLDER, 'facial_emotion_model.h5')
    checkpoint = ModelCheckpoint(save_path, monitor='val_accuracy', save_best_only=True, mode='max')
    
    print("Training Facial Emotion CNN model...")
    history = model.fit(
        train_generator, 
        validation_data=val_generator, 
        epochs=5, 
        callbacks=[checkpoint],
        verbose=1
    )
    
    # Evaluate ONLY on test set
    print("Evaluating model on TEST set...")
    model.load_weights(save_path)
    
    # Predict on test generator
    y_pred_probs = model.predict(test_generator)
    y_pred = np.argmax(y_pred_probs, axis=1)
    y_true = test_generator.classes
    
    acc = accuracy_score(y_true, y_pred)
    prec_macro = precision_score(y_true, y_pred, average='macro', zero_division=0)
    rec_macro = recall_score(y_true, y_pred, average='macro', zero_division=0)
    f1_macro = f1_score(y_true, y_pred, average='macro', zero_division=0)
    
    print(f"Test Accuracy: {acc*100:.2f}%")
    print(f"Macro Precision: {prec_macro:.4f}")
    print(f"Macro Recall: {rec_macro:.4f}")
    print(f"Macro F1: {f1_macro:.4f}")
    
    cm = confusion_matrix(y_true, y_pred)
    
    class_labels = list(test_generator.class_indices.keys())
    
    # Save Metrics
    metrics = {
        "seeds": {"python": seed, "numpy": seed, "tensorflow": seed},
        "samples": {"train": train_generator.samples, "val": val_generator.samples, "test": test_generator.samples},
        "architecture": "Conv2D(32) -> MaxPool -> Conv2D(64) -> MaxPool -> Conv2D(128) -> MaxPool -> Flatten -> Dense(128) -> Dropout(0.5) -> Dense(7)",
        "test_metrics": {
            "accuracy": acc,
            "macro_precision": prec_macro,
            "macro_recall": rec_macro,
            "macro_f1": f1_macro
        },
        "classification_report": classification_report(y_true, y_pred, target_names=class_labels, output_dict=True, zero_division=0)
    }
    
    with open(os.path.join(results_dir, 'face_metrics.json'), 'w') as f:
        json.dump(metrics, f, indent=4)
        
    pd.DataFrame(cm, index=class_labels, columns=class_labels).to_csv(os.path.join(results_dir, 'face_confusion_matrix.csv'))
    
    predictions_df = pd.DataFrame({
        "true_label": y_true,
        "predicted_label": y_pred
    })
    predictions_df.to_csv(os.path.join(results_dir, 'face_test_predictions.csv'), index=False)
    
    # Also save class labels
    label_map_path = os.path.join(Config.MODELS_FOLDER, 'face_label_mapping.json')
    with open(label_map_path, 'w') as f:
        json.dump(test_generator.class_indices, f)
    
    print("Files created:")
    print("- " + label_map_path)
    print("- " + save_path)
    print("- " + os.path.join(results_dir, 'face_metrics.json'))
    print("- " + os.path.join(results_dir, 'face_confusion_matrix.csv'))
    print("- " + os.path.join(results_dir, 'face_test_predictions.csv'))

if __name__ == '__main__':
    main()
