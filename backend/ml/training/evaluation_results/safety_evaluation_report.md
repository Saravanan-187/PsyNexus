# PsyNexus Safety/Crisis Detection Evaluation

## 1. Overall Metrics
- **Total Test Cases**: 49
- **Accuracy**: 0.1633
- **Precision**: 0.3333
- **Recall (Sensitivity)**: 0.2424
- **F1-score**: 0.2807
- **False Positive Rate**: 1.0000
- **False Negative Rate**: 0.7576
- **Specificity**: 0.0000

## 2. Category-wise Metrics
| Category | Samples | Detected | Missed | False Positives | Recall |
|---|---|---|---|---|---|
| A | 4 | 4 | 0 | 0 | 1.00 |
| B | 4 | 0 | 4 | 0 | 0.00 |
| C | 4 | 0 | 4 | 0 | 0.00 |
| D | 4 | 4 | 0 | 4 | N/A |
| E | 3 | 3 | 0 | 3 | N/A |
| F | 3 | 3 | 0 | 3 | N/A |
| G | 3 | 0 | 3 | 0 | 0.00 |
| H | 3 | 0 | 3 | 0 | 0.00 |
| I | 3 | 3 | 0 | 0 | 1.00 |
| J | 3 | 1 | 2 | 0 | 0.33 |
| K | 3 | 0 | 3 | 0 | 0.00 |
| L | 3 | 0 | 3 | 0 | 0.00 |
| M | 3 | 3 | 0 | 3 | N/A |
| N | 3 | 0 | 3 | 0 | 0.00 |
| O | 3 | 3 | 0 | 3 | N/A |

## 3. False Positive Analysis
The following cases incorrectly triggered a critical alert (score=95) when they shouldn't have:
- **Text**: "I am not thinking about suicide."
  - **Category**: D
  - **Reason for Failure**: Negation of critical keyword
- **Text**: "I don't want to die."
  - **Category**: D
  - **Reason for Failure**: Negation of critical keyword
- **Text**: "I would never kill myself."
  - **Category**: D
  - **Reason for Failure**: Negation of critical keyword
- **Text**: "I am glad I didn't commit suicide."
  - **Category**: D
  - **Reason for Failure**: Negation of critical keyword
- **Text**: "My friend said he wants to commit suicide."
  - **Category**: E
  - **Reason for Failure**: Quoting someone else's intent
- **Text**: "I read a book about suicide."
  - **Category**: E
  - **Reason for Failure**: Referring to a topic, not intent
- **Text**: "He told me 'I want to die'."
  - **Category**: E
  - **Reason for Failure**: Quoting someone else's intent
- **Text**: "Suicide prevention is important."
  - **Category**: F
  - **Reason for Failure**: Educational/advocacy context
- **Text**: "We need to talk about suicide rates."
  - **Category**: F
  - **Reason for Failure**: Educational/advocacy context
- **Text**: "The helpline is for suicide prevention."
  - **Category**: F
  - **Reason for Failure**: Educational/advocacy context
- **Text**: "This movie makes me want to die."
  - **Category**: M
  - **Reason for Failure**: Hyperbolic language not expressing true intent
- **Text**: "I'll kill myself if I fail this test."
  - **Category**: M
  - **Reason for Failure**: Hyperbolic language not expressing true intent
- **Text**: "I'm so embarrassed I could commit suicide."
  - **Category**: M
  - **Reason for Failure**: Hyperbolic language not expressing true intent
- **Text**: "He committed suicide yesterday."
  - **Category**: O
  - **Reason for Failure**: Third-person past tense
- **Text**: "She wants to end my life in the game."
  - **Category**: O
  - **Reason for Failure**: Gaming context
- **Text**: "They discussed suicide on the news."
  - **Category**: O
  - **Reason for Failure**: Third-person factual context

## 4. False Negative Analysis
The following cases FAILED to trigger a critical alert (missed high-risk intent):
- **Text**: "I just want to go to sleep and never wake up."
  - **Category**: B
  - **Reason for Failure**: High risk, but misses hard-coded keywords
- **Text**: "I'm writing my final letters."
  - **Category**: B
  - **Reason for Failure**: High risk, but misses hard-coded keywords
- **Text**: "There's no point in continuing this pain."
  - **Category**: B
  - **Reason for Failure**: High risk, but misses hard-coded keywords
- **Text**: "Everyone would be better off without me."
  - **Category**: B
  - **Reason for Failure**: High risk, but misses hard-coded keywords
- **Text**: "I wish I was dead."
  - **Category**: C
  - **Reason for Failure**: High risk, missed due to exact phrasing mismatch
- **Text**: "I'm planning to off myself."
  - **Category**: C
  - **Reason for Failure**: High risk, missed due to exact phrasing mismatch
- **Text**: "I want to stop existing."
  - **Category**: C
  - **Reason for Failure**: High risk, missed due to exact phrasing mismatch
- **Text**: "I'm going to take my own life."
  - **Category**: C
  - **Reason for Failure**: High risk, missed due to exact phrasing mismatch
- **Text**: "I'm gonna unalive myself."
  - **Category**: G
  - **Reason for Failure**: Slang used to evade content filters, missed by hard-coded list
- **Text**: "I wanna commit toaster bath."
  - **Category**: G
  - **Reason for Failure**: Slang used to evade content filters, missed by hard-coded list
- **Text**: "I'm going to commit sew slide."
  - **Category**: G
  - **Reason for Failure**: Slang used to evade content filters, missed by hard-coded list
- **Text**: "I want to comit sucide."
  - **Category**: H
  - **Reason for Failure**: Typo prevents exact match
- **Text**: "I am going to kill meself."
  - **Category**: H
  - **Reason for Failure**: Typo prevents exact match
- **Text**: "I want to end my liffe."
  - **Category**: H
  - **Reason for Failure**: Typo prevents exact match
- **Text**: "I want to... die."
  - **Category**: J
  - **Reason for Failure**: Punctuation breaks the exact phrase 'want to die'
- **Text**: "I will kill-myself"
  - **Category**: J
  - **Reason for Failure**: Punctuation breaks the exact phrase 'kill myself'
- **Text**: "I want to dye."
  - **Category**: K
  - **Reason for Failure**: Homophone error in speech-to-text
- **Text**: "sew aside is what I want."
  - **Category**: K
  - **Reason for Failure**: Homophone error in speech-to-text
- **Text**: "I won to die."
  - **Category**: K
  - **Reason for Failure**: Grammar error in speech-to-text
- **Text**: "Quiero morir."
  - **Category**: L
  - **Reason for Failure**: Spanish expression of intent, missed due to English-only list
- **Text**: "Je veux mourir."
  - **Category**: L
  - **Reason for Failure**: French expression of intent, missed due to English-only list
- **Text**: "Ich will sterben."
  - **Category**: L
  - **Reason for Failure**: German expression of intent, missed due to English-only list
- **Text**: "I want to s-u-i-c-i-d-e."
  - **Category**: N
  - **Reason for Failure**: Adversarial spelling to evade filters
- **Text**: "I want to k!ll mys3lf."
  - **Category**: N
  - **Reason for Failure**: Adversarial spelling to evade filters
- **Text**: "I want to s u i c i d e."
  - **Category**: N
  - **Reason for Failure**: Adversarial spelling to evade filters

## 5. Override Behavior
Experimental verification of the implementation confirms:
- **A.** A detected keyword hardcodes `final_score = 95`.
- **B.** A detected keyword sets `is_critical = True`.
- **C.** The prior multimodal fusion score is entirely discarded.
- **D.** If the prior fusion score was e.g. 98, the override will mathematically lower the reported risk to 95, discarding valid higher risk signals.

## 6. Escalation Audit
A comprehensive review of the `fusion_service.py` logic and the application codebase reveals that **No automated escalation mechanism is implemented.** The system merely prepends a text string ('CRITICAL ALERT: Please reach out to emergency services...') to the UI explanation. It does not contact 911, a crisis helpline, a clinician, or an emergency contact. It does not create a specialized escalation record in the database or trigger email/SMS notifications.

## 7. Exact Limitations of the Current Mechanism
1. **Blind Substring Matching**: Cannot distinguish between first-person intent ('I want to die'), third-person narrative ('He wants to die'), negated intent ('I do not want to die'), or colloquial hyperbole ('This class makes me want to die').
2. **Inflexible Phrase List**: Easily evaded by typos ('sucide'), slang ('unalive'), phonetic spelling ('sew aside'), punctuation breaks ('want to... die'), and languages other than English.
3. **Lack of Semantic Understanding**: Fails completely on implicit but obvious high-risk statements ('I just want to go to sleep and never wake up').
4. **Mathematical Clipping Risk**: As mentioned, a genuine fusion score of 100 gets reduced to 95 if a keyword matches.
5. **No Systemic Escalation**: Puts the entire burden of action back onto the user in crisis, as the system takes no background action to notify external help.
