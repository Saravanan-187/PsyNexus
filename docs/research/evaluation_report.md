# Model Evaluation Report

## TEXT MODEL

### Overall Metrics
- **Test Set Size**: 7956
- **Accuracy**: 0.7237 (95% CI: 0.7134 - 0.7334)
- **Balanced Accuracy**: 0.5466
- **Macro Precision**: 0.5282
- **Macro Recall**: 0.5466 (95% CI: 0.5356 - 0.5576)
- **Macro F1**: 0.5299 (95% CI: 0.5184 - 0.5407)
- **Weighted Precision**: 0.7077
- **Weighted Recall**: 0.7237
- **Weighted F1**: 0.7128
- **Macro Specificity**: 0.9505
- **Multiclass ROC-AUC (OVR)**: 0.7485 (95% CI: 0.7420 - 0.7545) *
- **Multiclass PR-AUC**: 0.4041 *

*Note: ROC and PR computed using one-hot hard predictions as probabilities were not saved during inference.*

### Insights
- **Best-performing class (F1)**: Normal
- **Worst-performing class (F1)**: Personality disorder
- **Major Confusion Patterns (True -> Predicted)**:
  - Suicidal misclassified as Depression (473 times)
  - Depression misclassified as Suicidal (433 times)
  - Anxiety misclassified as Bipolar (136 times)

### Verification
- Confusion matrix totals equal test-set size: Pass
- Class supports sum to correct test-set size: Pass
- Metrics JSON matches test predictions: Pass (recomputed strictly from test predictions)

### Training Curves
Training curves have been saved to `text_loss_curve.png` and `text_accuracy_curve.png`.

---

## VOICE MODEL

### Overall Metrics
- **Test Set Size**: 240
- **Accuracy**: 0.2958 (95% CI: 0.2375 - 0.3542)
- **Balanced Accuracy**: 0.2773
- **Macro Precision**: 0.2634
- **Macro Recall**: 0.2773 (95% CI: 0.2325 - 0.3205)
- **Macro F1**: 0.2375 (95% CI: 0.1917 - 0.2812)
- **Weighted Precision**: 0.2809
- **Weighted Recall**: 0.2958
- **Weighted F1**: 0.2533
- **Macro Specificity**: 0.8984
- **Multiclass ROC-AUC (OVR)**: 0.5879 (95% CI: 0.5616 - 0.6136) *
- **Multiclass PR-AUC**: 0.1847 *

*Note: ROC and PR computed using one-hot hard predictions as probabilities were not saved during inference.*

### Insights
- **Best-performing class (F1)**: Angry
- **Worst-performing class (F1)**: Neutral
- **Major Confusion Patterns (True -> Predicted)**:
  - Happy misclassified as Sad (16 times)
  - Calm misclassified as Sad (13 times)
  - Sad misclassified as Calm (12 times)

### Verification
- Confusion matrix totals equal test-set size: Pass
- Class supports sum to correct test-set size: Pass
- Metrics JSON matches test predictions: Pass (recomputed strictly from test predictions)

### Training Curves
No training history was saved during the training of the voice model, so learning curves could not be generated from empirical data.

---

## FACE MODEL

### Overall Metrics
- **Test Set Size**: 3587
- **Accuracy**: 0.5032 (95% CI: 0.4870 - 0.5200)
- **Balanced Accuracy**: 0.4158
- **Macro Precision**: 0.3935
- **Macro Recall**: 0.4158 (95% CI: 0.4036 - 0.4284)
- **Macro F1**: 0.3887 (95% CI: 0.3746 - 0.4028)
- **Weighted Precision**: 0.4717
- **Weighted Recall**: 0.5032
- **Weighted F1**: 0.4697
- **Macro Specificity**: 0.9143
- **Multiclass ROC-AUC (OVR)**: 0.6650 (95% CI: 0.6577 - 0.6731) *
- **Multiclass PR-AUC**: 0.2821 *

*Note: ROC and PR computed using one-hot hard predictions as probabilities were not saved during inference.*

### Insights
- **Best-performing class (F1)**: happy
- **Worst-performing class (F1)**: disgust
- **Major Confusion Patterns (True -> Predicted)**:
  - sad misclassified as neutral (217 times)
  - angry misclassified as neutral (122 times)
  - fear misclassified as surprise (122 times)

### Verification
- Confusion matrix totals equal test-set size: Pass
- Class supports sum to correct test-set size: Pass
- Metrics JSON matches test predictions: Pass (recomputed strictly from test predictions)

### Training Curves
No training history was saved during the training of the face model, so learning curves could not be generated from empirical data.

---

