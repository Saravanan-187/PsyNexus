# PsyNexus 🧠🎙️

**An AI-Driven Multimodal Voice, Text, and Emotion Analysis Framework for Early Mental Health Disorder Detection**

PsyNexus is a comprehensive, production-ready full-stack application designed to act as an early-warning diagnostic tool for mental wellness. It synergizes cutting-edge machine learning across three primary modalities:
1. **Acoustic Voice Analysis:** Extracts pitch, energy, and MFCC features using Librosa.
2. **Cognitive Text Sentiment:** Processes spoken transcripts via OpenAI's Whisper and analyzes semantic context using HuggingFace RoBERTa Transformer models.
3. **Facial Micro-Emotion Tracking:** Captures webcam frames and detects subtle emotional states (e.g., anxiety, sadness) using DeepFace and OpenCV.

These modalities are aggregated via a **Weighted Fusion Engine** to generate a single, unified mental wellness risk score, supplemented by dynamic clinical-style recommendations and downloadable PDF reports.

---

## 🌟 Key Features

- **Multimodal AI Pipeline**: Asynchronous processing of audio and video using Deep Neural Networks, LSTMs, and CNNs.
- **Dynamic Dashboard**: Beautiful React/Vite frontend featuring glassmorphism UI, interactive Chart.js analytics, and complete historical ledger.
- **Secure Authentication**: End-to-end JWT security with Bcrypt password hashing.
- **PDF Report Generation**: Clinical-grade risk assessment reports built programmatically via ReportLab.
- **Dockerized Infrastructure**: Complete containerization with Gunicorn & Nginx for rapid server deployment.
- **MongoDB Cloud**: Scalable NoSQL cloud database architecture mapping complex multi-modal object shapes.

---

## 🛠️ Technology Stack

| Layer | Technology |
|---|---|
| **Frontend** | React 18, Vite, Tailwind CSS, React Router, Chart.js, Axios, Lucide Icons |
| **Backend API** | Python 3.10, Flask, Flask-CORS, PyMongo, PyJWT, ReportLab, Gunicorn |
| **Machine Learning** | TensorFlow/Keras, Librosa, OpenCV, DeepFace, OpenAI Whisper, HuggingFace |
| **Database** | MongoDB Atlas |
| **DevOps** | Docker, Docker Compose, Nginx |

---

## ⚙️ Quick Start (Local Development)

### 1. Prerequisites
- Python 3.10+
- Node.js 18+
- MongoDB Atlas URI

### 2. Backend Setup
```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate
# Mac/Linux
source venv/bin/activate

pip install -r ../requirements.txt

# Start the Flask API on port 5000
python run.py
```

### 3. Frontend Setup
```bash
cd frontend
npm install

# Start the Vite React development server on port 5173
npm run dev
```

---

## 🐳 Quick Start (Docker Deployment)

PsyNexus is fully containerized. To deploy the application in a production-like environment (AWS, DigitalOcean, local server):

```bash
# From the root directory:
docker-compose up -d --build
```
*The frontend will be exposed on `http://localhost:80` and API requests will be securely proxy-passed to the Gunicorn backend.*

---

## 🔗 Core API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| **POST** | `/api/auth/register` | Create a new secure account. |
| **POST** | `/api/auth/login` | Authenticate and receive JWT. |
| **POST** | `/api/voice/analyze` | Upload `.wav` to extract ML acoustic features. |
| **POST** | `/api/voice/transcribe` | Upload `.wav` to extract text via Whisper. |
| **POST** | `/api/emotion/analyze` | Upload webcam `.jpg` to extract facial emotion logic. |
| **POST** | `/api/text/analyze` | Push transcript JSON for transformer sentiment mapping. |
| **POST** | `/api/assessment/fuse` | Trigger the weighted fusion algorithm. |
| **GET** | `/api/assessment/history` | Pull historical ledge for dashboard analytics. |
| **POST** | `/api/assessment/report` | Stream compiled PDF blob securely back to client. |

---

## 📂 Project Architecture

```text
PsyNexus/
├── backend/
│   ├── ml/                 # Machine learning training pipelines (CNN/LSTM/DNN)
│   ├── routes/             # Flask Blueprint API controllers
│   ├── services/           # Core AI processing logic (Librosa, Whisper, DeepFace)
│   ├── database.py         # MongoDB data access object (DAO)
│   ├── app.py              # Flask initialization
│   └── run.py              # WSGI Gunicorn entrypoint
├── frontend/
│   ├── src/
│   │   ├── components/     # Reusable React UI (VoiceRecorder, ScoreCard)
│   │   ├── pages/          # Full-page routing wrappers (Assessment, Dashboard)
│   │   └── services/       # Axios API integration layer
│   ├── tailwind.config.js  # Glassmorphism aesthetic tokens
│   └── nginx.conf          # Reverse proxy configurations
├── docker-compose.yml      # Multi-container orchestration
└── requirements.txt        # Python dependency manifest
```

*Developed as an advanced full-stack artificial intelligence academic project.*
