# PsyNexus: An AI-Driven Multimodal Voice, Text, and Emotion Analysis Framework for Early Mental Health Disorder Detection

## Abstract
Mental health disorders are increasingly prevalent, yet early detection remains a significant challenge due to the subjective nature of traditional diagnostic methods. This paper presents *PsyNexus*, a comprehensive, multimodal Artificial Intelligence framework designed for the early detection of mental health risks. PsyNexus synergizes three distinct modalities: acoustic voice analysis, natural language cognitive sentiment evaluation, and facial micro-emotion tracking. By utilizing a custom Weighted Fusion Engine with a heuristic keyword override, the system aggregates these disparate data streams into a unified mental wellness risk score. A secondary therapeutic conversational agent is integrated to provide immediate empathetic feedback. The proposed system demonstrates a scalable, cloud-ready architecture capable of offering real-time, objective, and clinical-grade mental health assessments.

## 1. Introduction
Traditional psychological assessments rely heavily on self-reported questionnaires and subjective clinical observations. While effective, these methods are prone to bias and often occur late in the progression of mental health disorders. Recent advancements in deep learning, natural language processing (NLP), and computer vision offer new avenues for objective, continuous monitoring. 

*PsyNexus* is introduced as a proactive, non-invasive diagnostic aid. The system continuously captures and processes user input through a webcam and microphone, utilizing a sophisticated blend of machine learning models, computer vision, natural language processing, and heuristic algorithms to form a Multimodal AI Framework.

## 2. System Architecture
The PsyNexus framework is built upon a modern, distributed full-stack architecture, ensuring low latency in data processing and high scalability.
*   **Client Layer (Frontend):** Developed using React 18 and Vite, it features a glassmorphism UI designed to reduce cognitive load.
*   **API & Processing Layer (Backend):** A robust Python-based Flask API serves as the orchestration layer for asynchronous data processing.
*   **Data Persistence Layer:** MongoDB Atlas is utilized as a flexible NoSQL database to store complex multimodal assessment data.
*   **Deployment:** The entire framework is containerized using Docker and Docker Compose, utilizing Gunicorn and Nginx for production-grade load balancing.

## 3. Proposed Methodology
The core innovation of PsyNexus lies in its multi-layered approach to distress detection. The following sections provide a detailed breakdown of the algorithms, techniques, and methods used in this project, categorized by modality:

### 3.1 Acoustic Voice Analysis (Audio/Speech Modality)
The project uses **Librosa** for Digital Signal Processing (DSP) to extract quantitative acoustic biomarkers from voice recordings:
*   **Mel-Frequency Cepstral Coefficients (MFCCs):** Extracts 13 standard coefficients to represent the short-term power spectrum of the user's voice.
*   **Pitch Analysis (Fundamental Frequency):** Extracted using the `piptrack` algorithm to detect variations in vocal tone.
*   **Energy (Root Mean Square - RMS):** Calculates the loudness/energy of the audio signal.
*   **Zero Crossing Rate (ZCR):** Measures the rate of sign-changes along a signal, often associated with noisiness or stress in speech.
*   **Spectral Centroid:** Calculates the "center of mass" of the spectrum to determine where the majority of the sound's energy is concentrated.
*   **Speech Rate Approximation:** Uses onset/beat detection to count the number of detected syllables/beats divided by the audio duration.

### 3.2 Speech-to-Text (ASR)
*   **Model:** OpenAI Whisper (base model)
*   **Method:** Converts the user's spoken audio into text transcripts (Automatic Speech Recognition). It uses Librosa to preprocess the audio into a 16000Hz mono floating-point numpy array before feeding it into the Whisper neural network.

### 3.3 Cognitive Text Sentiment Analysis (NLP)
The project analyzes the spoken transcript for cognitive signs of distress using two distinct approaches:
*   **Transformer Pipelines:** Uses a pre-trained HuggingFace RoBERTa model (`cardiffnlp/twitter-roberta-base-sentiment`). This transformer architecture evaluates the semantic context and returns confidence scores for three classes: Positive, Negative, and Neutral.
*   **Custom LSTM Architecture:** The repository also includes a custom training pipeline (`train_text_model.py`) using TensorFlow/Keras. This model uses:
    *   Text Tokenization & Sequence Padding for data preparation.
    *   Word Embeddings to convert text into dense vectors.
    *   Long Short-Term Memory (LSTM) Networks combined with Dropout and Dense (ReLU/Softmax) layers for sequential pattern recognition and multi-class sentiment classification.

### 3.4 Facial Micro-Emotion Tracking (Computer Vision)
*   **Models & Libraries:** Uses OpenCV for image handling and the DeepFace framework for neural network-based facial analysis.
*   **Method:** DeepFace utilizes underlying Convolutional Neural Networks (CNNs) to analyze webcam frames and extract confidence percentages for 6 target micro-emotions: Happy, Sad, Angry, Fear, Neutral, and Surprise.

### 3.5 Multimodal Weighted Fusion Algorithm (Decision Engine)
To generate a single mental wellness risk score (0-100), the project doesn't just average the data; it uses a custom Weighted Fusion Engine (`fusion_service.py`):
*   **Weighted Aggregation:**
    *   *Text Sentiment (Spoken Content):* Weighted at 40% (Cognitive language is treated as the strongest explicit indicator).
    *   *Facial Expressions (Micro-emotions):* Weighted at 30%.
    *   *Acoustic Patterns (Voice Tone/Energy):* Weighted at 30%.
*   **Heuristic Critical Keyword Override:** The algorithm incorporates a clinical fail-safe. If specific severe distress keywords (e.g., "suicide", "want to die") are detected in the transcript via substring matching, the mathematical weighting is entirely bypassed. The score is immediately forced to 95 (High Risk), and a critical clinical alert is appended to the assessment.

## 4. Secondary Features and User Support
Beyond diagnosis, PsyNexus provides immediate supportive mechanisms and utilities:

### 4.1 Conversational AI (Therapeutic Chatbot)
*   **Model:** Meta LLaMA-3 (8B Instruct) accessed via the OpenRouter API.
*   **Technique:** Uses Prompt Engineering / System Prompting to instruct the LLM to act as a warm, professional, and short-form mental health companion. It maintains a sliding context window (keeping the last 10 messages) to ensure contextual awareness without exceeding token limits.

### 4.2 Security & Utility Methods
*   **Authentication:** Uses Bcrypt for cryptographic password hashing and JSON Web Tokens (JWT) for stateless API security.
*   **Document Generation:** Uses programmatic canvas drawing via ReportLab to generate dynamic, clinical-grade PDF assessment reports.

## 5. Conclusion
The PsyNexus framework demonstrates the viability of combining NLP, Computer Vision, and DSP into a cohesive, web-based application for mental health screening. By employing a weighted fusion strategy and fail-safe clinical heuristics, the system mitigates the unreliability of single-modality models. Future work will focus on expanding the clinical dataset for the custom LSTM model, improving longitudinal tracking over extended periods, and conducting clinical trials to validate the system's diagnostic accuracy against traditional psychiatric evaluations.
