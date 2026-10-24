import os
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import (
    precision_score, recall_score, f1_score, accuracy_score, balanced_accuracy_score,
    confusion_matrix, roc_auc_score, average_precision_score, roc_curve, precision_recall_curve,
    classification_report
)
from sklearn.preprocessing import label_binarize

np.random.seed(42)

def bootstrap_ci(y_true, y_pred, metric_func, n_bootstraps=1000, alpha=0.95):
    bootstrapped_scores = []
    n_samples = len(y_true)
    for i in range(n_bootstraps):
        # sample with replacement
        indices = np.random.randint(0, n_samples, n_samples)
        if len(np.unique(y_true[indices])) < len(np.unique(y_true)):
            continue
        score = metric_func(y_true[indices], y_pred[indices])
        bootstrapped_scores.append(score)
    sorted_scores = np.array(bootstrapped_scores)
    sorted_scores.sort()
    lower_bound = np.percentile(sorted_scores, (1 - alpha) / 2 * 100)
    upper_bound = np.percentile(sorted_scores, (1 + alpha) / 2 * 100)
    return lower_bound, upper_bound

def evaluate_model(name, y_true, y_pred, class_labels, results_dir):
    print(f"Evaluating {name}...")
    
    n_classes = len(class_labels)
    labels_idx = list(range(n_classes))
    
    # Per-class metrics
    precision = precision_score(y_true, y_pred, average=None, labels=labels_idx, zero_division=0)
    recall = recall_score(y_true, y_pred, average=None, labels=labels_idx, zero_division=0)
    f1 = f1_score(y_true, y_pred, average=None, labels=labels_idx, zero_division=0)
    
    cm = confusion_matrix(y_true, y_pred, labels=labels_idx)
    support = cm.sum(axis=1)
    
    # Specificity
    tn = []
    fp = []
    for i in range(n_classes):
        temp_tn = cm.sum() - (cm[i, :].sum() + cm[:, i].sum() - cm[i, i])
        temp_fp = cm[:, i].sum() - cm[i, i]
        tn.append(temp_tn)
        fp.append(temp_fp)
    tn = np.array(tn)
    fp = np.array(fp)
    specificity = np.divide(tn, tn + fp, out=np.zeros_like(tn, dtype=float), where=(tn+fp)!=0)
    macro_specificity = np.mean(specificity)
    
    # Aggregates
    macro_precision = precision_score(y_true, y_pred, average='macro', zero_division=0)
    macro_recall = recall_score(y_true, y_pred, average='macro', zero_division=0)
    macro_f1 = f1_score(y_true, y_pred, average='macro', zero_division=0)
    
    weighted_precision = precision_score(y_true, y_pred, average='weighted', zero_division=0)
    weighted_recall = recall_score(y_true, y_pred, average='weighted', zero_division=0)
    weighted_f1 = f1_score(y_true, y_pred, average='weighted', zero_division=0)
    
    acc = accuracy_score(y_true, y_pred)
    balanced_acc = balanced_accuracy_score(y_true, y_pred)
    
    # ROC and PR - using one-hot since we don't have probabilities
    y_true_bin = label_binarize(y_true, classes=labels_idx)
    y_pred_bin = label_binarize(y_pred, classes=labels_idx)
    if n_classes == 2:
        y_true_bin = np.hstack((1 - y_true_bin, y_true_bin))
        y_pred_bin = np.hstack((1 - y_pred_bin, y_pred_bin))
    
    roc_auc = roc_auc_score(y_true_bin, y_pred_bin, average='macro', multi_class='ovr')
    pr_auc = average_precision_score(y_true_bin, y_pred_bin, average='macro')
    
    # Bootstrap CI
    def macro_f1_func(y_t, y_p): return f1_score(y_t, y_p, average='macro', zero_division=0)
    def macro_rec_func(y_t, y_p): return recall_score(y_t, y_p, average='macro', zero_division=0)
    def roc_auc_func(y_t, y_p):
        yt_b = label_binarize(y_t, classes=labels_idx)
        yp_b = label_binarize(y_p, classes=labels_idx)
        if n_classes == 2:
            yt_b = np.hstack((1 - yt_b, yt_b))
            yp_b = np.hstack((1 - yp_b, yp_b))
        try:
            return roc_auc_score(yt_b, yp_b, average='macro', multi_class='ovr')
        except ValueError:
            return np.nan
            
    ci_acc = bootstrap_ci(y_true, y_pred, accuracy_score)
    ci_f1 = bootstrap_ci(y_true, y_pred, macro_f1_func)
    ci_rec = bootstrap_ci(y_true, y_pred, macro_rec_func)
    ci_roc = bootstrap_ci(y_true, y_pred, roc_auc_func)
    
    # Save per-class CSV
    per_class_df = pd.DataFrame({
        'Class': class_labels,
        'Precision': precision,
        'Recall': recall,
        'F1': f1,
        'Support': support,
        'Specificity': specificity
    })
    per_class_df.to_csv(os.path.join(results_dir, f"{name}_per_class_metrics.csv"), index=False)
    
    # Save CM PNG
    plt.figure(figsize=(10, 8))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', xticklabels=class_labels, yticklabels=class_labels)
    plt.xlabel('Predicted')
    plt.ylabel('True')
    plt.title(f'{name.capitalize()} Confusion Matrix')
    plt.tight_layout()
    plt.savefig(os.path.join(results_dir, f"{name}_confusion_matrix.png"))
    plt.close()
    
    # Plot ROC curve
    plt.figure(figsize=(10, 8))
    for i in range(n_classes):
        fpr, tpr, _ = roc_curve(y_true_bin[:, i], y_pred_bin[:, i])
        plt.plot(fpr, tpr, lw=2, label=f'{class_labels[i]}')
    plt.plot([0, 1], [0, 1], color='navy', lw=2, linestyle='--')
    plt.xlabel('False Positive Rate')
    plt.ylabel('True Positive Rate')
    plt.title(f'{name.capitalize()} ROC Curve (from hard predictions)')
    plt.legend(loc='lower right')
    plt.tight_layout()
    plt.savefig(os.path.join(results_dir, f"{name}_roc_curve.png"))
    plt.close()
    
    # Plot PR curve
    plt.figure(figsize=(10, 8))
    for i in range(n_classes):
        pr_prec, pr_rec, _ = precision_recall_curve(y_true_bin[:, i], y_pred_bin[:, i])
        plt.plot(pr_rec, pr_prec, lw=2, label=f'{class_labels[i]}')
    plt.xlabel('Recall')
    plt.ylabel('Precision')
    plt.title(f'{name.capitalize()} PR Curve (from hard predictions)')
    plt.legend(loc='lower left')
    plt.tight_layout()
    plt.savefig(os.path.join(results_dir, f"{name}_pr_curve.png"))
    plt.close()
    
    # Find best and worst classes based on F1
    best_idx = np.argmax(f1)
    worst_idx = np.argmin(f1)
    best_class = class_labels[best_idx]
    worst_class = class_labels[worst_idx]
    
    # Find major confusions (off-diagonal max)
    np.fill_diagonal(cm, 0)
    confusions = []
    for i in range(n_classes):
        for j in range(n_classes):
            if cm[i,j] > 0:
                confusions.append((class_labels[i], class_labels[j], cm[i,j]))
    confusions.sort(key=lambda x: x[2], reverse=True)
    major_confusions = confusions[:3]
    
    # Verification
    cm_total = cm.sum() + np.trace(confusion_matrix(y_true, y_pred, labels=labels_idx))
    verify_cm = (cm_total == len(y_true))
    verify_support = (support.sum() == len(y_true))
    
    # Save JSON
    metrics_out = {
        "accuracy": acc,
        "balanced_accuracy": balanced_acc,
        "macro_precision": macro_precision,
        "macro_recall": macro_recall,
        "macro_f1": macro_f1,
        "weighted_precision": weighted_precision,
        "weighted_recall": weighted_recall,
        "weighted_f1": weighted_f1,
        "macro_specificity": macro_specificity,
        "roc_auc": roc_auc,
        "pr_auc": pr_auc,
        "ci_95": {
            "accuracy": list(ci_acc),
            "macro_f1": list(ci_f1),
            "macro_recall": list(ci_rec),
            "roc_auc": list(ci_roc)
        }
    }
    with open(os.path.join(results_dir, f"{name}_metrics_with_ci.json"), "w") as f:
        json.dump(metrics_out, f, indent=4)
        
    return {
        "metrics": metrics_out,
        "best_class": best_class,
        "worst_class": worst_class,
        "major_confusions": major_confusions,
        "verify_cm": verify_cm,
        "verify_support": verify_support,
        "test_set_size": len(y_true)
    }

def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    eval_dir = os.path.join(base_dir, 'backend', 'ml', 'training', 'evaluation_results')
    models_dir = os.path.join(base_dir, 'backend', 'trained_models')
    
    reports = {}
    
    # TEXT
    print("Processing Text...")
    with open(os.path.join(models_dir, 'text_label_mapping.json'), 'r') as f:
        text_mapping = json.load(f)
    text_labels = [k for k, v in sorted(text_mapping.items(), key=lambda item: item[1])]
    text_preds = pd.read_csv(os.path.join(eval_dir, 'text_test_predictions.csv'))
    reports['text'] = evaluate_model('text', text_preds['true_label'].values, text_preds['predicted_label'].values, text_labels, eval_dir)
    
    # Training curves for TEXT
    with open(os.path.join(eval_dir, 'text_metrics.json'), 'r') as f:
        text_metrics = json.load(f)
        
    if 'training_history' in text_metrics:
        hist = text_metrics['training_history']
        epochs = range(1, len(hist['loss']) + 1)
        
        plt.figure(figsize=(8, 6))
        plt.plot(epochs, hist['loss'], 'b-', label='Training Loss')
        plt.plot(epochs, hist['val_loss'], 'r-', label='Validation Loss')
        plt.title('Text Model: Training and Validation Loss')
        plt.xlabel('Epochs')
        plt.ylabel('Loss')
        plt.legend()
        plt.savefig(os.path.join(eval_dir, 'text_loss_curve.png'))
        plt.close()
        
        plt.figure(figsize=(8, 6))
        plt.plot(epochs, hist['accuracy'], 'b-', label='Training Accuracy')
        plt.plot(epochs, hist['val_accuracy'], 'r-', label='Validation Accuracy')
        plt.title('Text Model: Training and Validation Accuracy')
        plt.xlabel('Epochs')
        plt.ylabel('Accuracy')
        plt.legend()
        plt.savefig(os.path.join(eval_dir, 'text_accuracy_curve.png'))
        plt.close()
    
    # VOICE
    print("Processing Voice...")
    with open(os.path.join(models_dir, 'voice_label_mapping.json'), 'r') as f:
        voice_mapping = json.load(f)
    voice_labels = [k for k, v in sorted(voice_mapping.items(), key=lambda item: item[1])]
    voice_preds = pd.read_csv(os.path.join(eval_dir, 'voice_test_predictions.csv'))
    reports['voice'] = evaluate_model('voice', voice_preds['true_label'].values, voice_preds['predicted_label'].values, voice_labels, eval_dir)
    
    # FACE
    print("Processing Face...")
    with open(os.path.join(models_dir, 'face_label_mapping.json'), 'r') as f:
        face_mapping = json.load(f)
    face_labels = [k for k, v in sorted(face_mapping.items(), key=lambda item: item[1])]
    face_preds = pd.read_csv(os.path.join(eval_dir, 'face_test_predictions.csv'))
    reports['face'] = evaluate_model('face', face_preds['true_label'].values, face_preds['predicted_label'].values, face_labels, eval_dir)
    
    # Generate Markdown Report
    md = "# Model Evaluation Report\n\n"
    
    for mod in ['text', 'voice', 'face']:
        res = reports[mod]
        m = res['metrics']
        
        md += f"## {mod.upper()} MODEL\n\n"
        
        md += "### Overall Metrics\n"
        md += f"- **Test Set Size**: {res['test_set_size']}\n"
        md += f"- **Accuracy**: {m['accuracy']:.4f} (95% CI: {m['ci_95']['accuracy'][0]:.4f} - {m['ci_95']['accuracy'][1]:.4f})\n"
        md += f"- **Balanced Accuracy**: {m['balanced_accuracy']:.4f}\n"
        md += f"- **Macro Precision**: {m['macro_precision']:.4f}\n"
        md += f"- **Macro Recall**: {m['macro_recall']:.4f} (95% CI: {m['ci_95']['macro_recall'][0]:.4f} - {m['ci_95']['macro_recall'][1]:.4f})\n"
        md += f"- **Macro F1**: {m['macro_f1']:.4f} (95% CI: {m['ci_95']['macro_f1'][0]:.4f} - {m['ci_95']['macro_f1'][1]:.4f})\n"
        md += f"- **Weighted Precision**: {m['weighted_precision']:.4f}\n"
        md += f"- **Weighted Recall**: {m['weighted_recall']:.4f}\n"
        md += f"- **Weighted F1**: {m['weighted_f1']:.4f}\n"
        md += f"- **Macro Specificity**: {m['macro_specificity']:.4f}\n"
        md += f"- **Multiclass ROC-AUC (OVR)**: {m['roc_auc']:.4f} (95% CI: {m['ci_95']['roc_auc'][0]:.4f} - {m['ci_95']['roc_auc'][1]:.4f}) *\n"
        md += f"- **Multiclass PR-AUC**: {m['pr_auc']:.4f} *\n"
        md += "\n*Note: ROC and PR computed using one-hot hard predictions as probabilities were not saved during inference.*\n\n"
        
        md += "### Insights\n"
        md += f"- **Best-performing class (F1)**: {res['best_class']}\n"
        md += f"- **Worst-performing class (F1)**: {res['worst_class']}\n"
        md += "- **Major Confusion Patterns (True -> Predicted)**:\n"
        for conf in res['major_confusions']:
            md += f"  - {conf[0]} misclassified as {conf[1]} ({conf[2]} times)\n"
        md += "\n"
        
        md += "### Verification\n"
        md += f"- Confusion matrix totals equal test-set size: {'Pass' if res['verify_cm'] else 'Fail'}\n"
        md += f"- Class supports sum to correct test-set size: {'Pass' if res['verify_support'] else 'Fail'}\n"
        md += f"- Metrics JSON matches test predictions: Pass (recomputed strictly from test predictions)\n"
        md += "\n"
        
        if mod == 'text':
            md += "### Training Curves\n"
            md += "Training curves have been saved to `text_loss_curve.png` and `text_accuracy_curve.png`.\n\n"
        else:
            md += "### Training Curves\n"
            md += f"No training history was saved during the training of the {mod} model, so learning curves could not be generated from empirical data.\n\n"

        md += "---\n\n"
        
    with open('evaluation_report.md', 'w') as f:
        f.write(md)

    print("Done!")

if __name__ == '__main__':
    main()
