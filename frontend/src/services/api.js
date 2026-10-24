import axios from 'axios';

// Initialize Axios instance.
// Note: baseURL is '/api' locally because we already set up a proxy in vite.config.js to route to Flask (port 5000)
// In production, we will use the VITE_API_URL environment variable pointing to the Render backend.
const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || '/api',
});

// Request Interceptor: Automatically inject the JWT token into every outgoing request
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// --- AUTHENTICATION SERVICES ---
export const authService = {
  register: (data) => api.post('/auth/register', data),
  login: (data) => api.post('/auth/login', data),
};

// --- MULTIMODAL ANALYSIS SERVICES ---
export const analysisService = {
  transcribeAudio: (audioBlob) => {
    const formData = new FormData();
    formData.append('audio', audioBlob, 'audio.wav');
    return api.post('/voice/transcribe', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  
  analyzeVoice: (audioBlob, transcript = null) => {
    const formData = new FormData();
    formData.append('audio', audioBlob, 'audio.wav');
    if (transcript !== null) {
      formData.append('transcript', transcript);
    }
    return api.post('/voice/analyze', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },

  analyzeEmotion: (imageBlob) => {
    const formData = new FormData();
    formData.append('image', imageBlob, 'face.jpg');
    return api.post('/emotion/analyze', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },

  analyzeText: (text) => api.post('/text/analyze', { text }),
};

// --- CORE ASSESSMENT & REPORT SERVICES ---
export const assessmentService = {
  fuse: (data) => api.post('/assessment/fuse', data),
  
  save: (data) => api.post('/assessment/save', data),
  
  getHistory: () => api.get('/assessment/history'),
  
  downloadReport: async (data) => {
    // We must specify responseType 'blob' so Axios doesn't convert the PDF into a raw string
    const response = await api.post('/assessment/report', data, {
      responseType: 'blob', 
    });
    
    // Create a temporary hidden anchor link to trigger the browser's download prompt
    const url = window.URL.createObjectURL(new Blob([response.data]));
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', 'PsyNexus_Mental_Wellness_Report.pdf');
    document.body.appendChild(link);
    link.click();
    
    // Cleanup
    link.parentNode.removeChild(link);
    window.URL.revokeObjectURL(url);
    
    return true;
  }
};

// --- AI THERAPIST SERVICES ---
export const chatService = {
  sendMessage: (formData) => api.post('/chat/message', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  })
};

export default api;
