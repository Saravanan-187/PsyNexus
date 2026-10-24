import React, { useState, useRef, useEffect } from 'react';
import { Mic, Send, Camera, Activity, AlertTriangle } from 'lucide-react';
import { chatService } from '../services/api';

// WAV encoder helper function reused from VoiceRecorder
function audioBufferToWav(buffer) {
  let numOfChan = buffer.numberOfChannels,
      length = buffer.length * numOfChan * 2 + 44,
      bufferArray = new ArrayBuffer(length),
      view = new DataView(bufferArray),
      channels = [], i, sample, offset = 0, pos = 0;
  function setUint16(data) { view.setUint16(offset, data, true); offset += 2; }
  function setUint32(data) { view.setUint32(offset, data, true); offset += 4; }
  setUint32(0x46464952); setUint32(length - 8); setUint32(0x45564157);
  setUint32(0x20746d66); setUint32(16); setUint16(1); setUint16(numOfChan);
  setUint32(buffer.sampleRate); setUint32(buffer.sampleRate * 2 * numOfChan);
  setUint16(numOfChan * 2); setUint16(16); setUint32(0x61746164); setUint32(buffer.length * 2 * numOfChan);
  for(i = 0; i < buffer.numberOfChannels; i++) channels.push(buffer.getChannelData(i));
  while(pos < buffer.length) {
    for(i = 0; i < numOfChan; i++) {
      sample = Math.max(-1, Math.min(1, channels[i][pos]));
      sample = (0.5 + sample < 0 ? sample * 32768 : sample * 32767)|0;
      view.setInt16(offset, sample, true); offset += 2;
    }
    pos++;
  }
  return new Blob([bufferArray], {type: "audio/wav"});
}

export default function TherapistChat() {
  const [messages, setMessages] = useState([
    { role: 'assistant', content: "Hi there. I'm Nexi, your therapy companion. How are you feeling today? You can press the Talk button to speak with me." }
  ]);
  const [isRecording, setIsRecording] = useState(false);
  const [isProcessing, setIsProcessing] = useState(false);
  const [riskData, setRiskData] = useState({ score: 0, level: 'Unknown' });
  const [safetyState, setSafetyState] = useState(null);
  
  const videoRef = useRef(null);
  const canvasRef = useRef(null);
  const streamRef = useRef(null);
  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);
  const chatEndRef = useRef(null);

  // Auto-scroll chat to bottom
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  // Start webcam for continuous background observation
  useEffect(() => {
    const startCamera = async () => {
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ 
          video: true, 
          audio: {
            channelCount: 1,
            echoCancellation: true,
            noiseSuppression: true,
            autoGainControl: true,
          }
        });
        streamRef.current = stream;
        if (videoRef.current) {
          // Only map video track to the visual element, keep audio track isolated for the MediaRecorder
          const videoStream = new MediaStream([stream.getVideoTracks()[0]]);
          videoRef.current.srcObject = videoStream;
        }
      } catch (err) {
        console.error("Camera/Mic access denied:", err);
        alert("Camera and Microphone access are required for interactive therapy.");
      }
    };
    startCamera();
    return () => {
      if (streamRef.current) streamRef.current.getTracks().forEach(track => track.stop());
    };
  }, []);

  const captureFaceSnapshot = () => {
    return new Promise((resolve) => {
      if (videoRef.current && canvasRef.current) {
        const video = videoRef.current;
        const canvas = canvasRef.current;
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;
        const ctx = canvas.getContext('2d');
        ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
        canvas.toBlob(resolve, 'image/jpeg');
      } else {
        resolve(null);
      }
    });
  };

  const startRecording = () => {
    if (!streamRef.current) return;
    try {
      const audioStream = new MediaStream([streamRef.current.getAudioTracks()[0]]);
      mediaRecorderRef.current = new MediaRecorder(audioStream);
      audioChunksRef.current = [];

      mediaRecorderRef.current.ondataavailable = (e) => {
        if (e.data.size > 0) audioChunksRef.current.push(e.data);
      };

      mediaRecorderRef.current.onstop = async () => {
        setIsProcessing(true);
        // Take a face snapshot exactly as they finish speaking
        const faceBlob = await captureFaceSnapshot();
        
        // Convert audio chunk to raw WAV
        const rawBlob = new Blob(audioChunksRef.current);
        const arrayBuffer = await rawBlob.arrayBuffer();
        const audioContext = new (window.AudioContext || window.webkitAudioContext)();
        const audioBuffer = await audioContext.decodeAudioData(arrayBuffer);
        const wavBlob = audioBufferToWav(audioBuffer);

        await sendPayload(wavBlob, faceBlob);
      };

      mediaRecorderRef.current.start();
      setIsRecording(true);
    } catch (err) {
      console.error("Recording error:", err);
    }
  };

  const stopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
    }
  };

  const sendPayload = async (audioBlob, imageBlob) => {
    const formData = new FormData();
    formData.append('audio', audioBlob, 'voice.wav');
    if (imageBlob) formData.append('image', imageBlob, 'face.jpg');
    
    // Pass chat history context so the LLM remembers the conversation
    // Only send the LLM messages (user and assistant), hide the system instructions
    const conversationHistory = messages.map(m => ({ role: m.role, content: m.content }));
    formData.append('history', JSON.stringify(conversationHistory));

    try {
      const res = await chatService.sendMessage(formData);
      const data = res.data;
      
      // Update UI with the transcribed text, AI reply, and new risk score
      setMessages(prev => [
        ...prev, 
        { role: 'user', content: data.user_message },
        { role: 'assistant', content: data.ai_reply }
      ]);
      setRiskData({ score: data.fusion_result.final_score, level: data.fusion_result.risk_level });
      setSafetyState(data.safety_state);
      
    } catch (err) {
      console.error("Chat API error:", err);
      if (err.response && err.response.status === 401) {
        setMessages(prev => [...prev, { role: 'assistant', content: "It looks like you aren't logged in. Please sign in to talk with me!" }]);
      } else {
        setMessages(prev => [...prev, { role: 'assistant', content: "I'm sorry, I'm having trouble hearing you right now." }]);
      }
    } finally {
      setIsProcessing(false);
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-3 sm:py-5 grid grid-cols-1 lg:grid-cols-[72fr_28fr] gap-6 items-stretch h-auto lg:h-[calc(100vh-5.5rem)] lg:min-h-[580px] lg:max-h-[820px]">
      
      {/* Left Column: Chat Window */}
      <div className="glass-panel rounded-3xl flex flex-col overflow-hidden shadow-2xl border border-white/10 h-[560px] lg:h-full">
        {/* Chat Header */}
        <div className="px-6 py-4 border-b border-white/10 bg-white/5 flex items-center justify-between">
          <div className="flex items-center gap-3.5">
            <div className="w-11 h-11 rounded-full overflow-hidden bg-blue-950/60 flex items-center justify-center shadow-md shadow-blue-600/25 border border-blue-400/40 shrink-0 p-0.5">
              <img 
                src="/nexi-therapist.png" 
                alt="Dr.Nexi" 
                className="w-full h-full object-contain"
              />
            </div>
            <div className="flex flex-col justify-center">
              <h2 className="font-bold text-base md:text-lg leading-tight text-white font-display">Dr.Nexi</h2>
              <p className="text-xs text-blue-300/80 font-medium">Here for you, anytime</p>
            </div>
          </div>
        </div>

        {/* Chat Messages */}
        <div className="flex-1 overflow-y-auto px-6 py-5 space-y-4">
          {/* Welcome Therapist Profile Card */}
          <div className="flex flex-col items-center justify-center text-center py-5 px-4 mb-4 rounded-2xl bg-gradient-to-b from-blue-950/30 via-slate-900/30 to-transparent border border-blue-500/10">
            <div className="mb-3">
              <div className="w-20 h-20 rounded-full overflow-hidden bg-blue-950/70 p-1 border-2 border-blue-400/40 shadow-xl shadow-blue-600/20 flex items-center justify-center">
                <img 
                  src="/nexi-therapist.png" 
                  alt="Dr.Nexi" 
                  className="w-full h-full object-contain"
                />
              </div>
            </div>
            <h3 className="font-bold text-base md:text-lg text-white font-display">Dr.Nexi</h3>
          </div>

          {messages.map((msg, idx) => (
            <div key={idx} className={`flex gap-3 items-end ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
              {msg.role === 'assistant' && (
                <div className="w-8 h-8 rounded-full overflow-hidden bg-blue-950/80 border border-blue-400/30 shrink-0 mb-1 shadow-sm flex items-center justify-center">
                  <img 
                    src="/nexi-therapist.png" 
                    alt="Dr.Nexi" 
                    className="w-full h-full object-contain"
                  />
                </div>
              )}
              <div className={`max-w-[85%] md:max-w-[75%] lg:max-w-[68%] rounded-2xl px-4.5 py-3 md:px-5 md:py-3.5 text-sm md:text-[15px] leading-relaxed shadow-lg ${
                msg.role === 'user' 
                  ? 'bg-blue-600 text-white rounded-tr-sm' 
                  : 'bg-slate-800/90 border border-white/10 text-slate-200 rounded-tl-sm'
              }`}>
                {msg.content}
              </div>
            </div>
          ))}
          {isProcessing && (
            <div className="flex gap-3 items-end justify-start">
              <div className="w-8 h-8 rounded-full overflow-hidden bg-blue-950/80 border border-blue-400/30 shrink-0 mb-1 shadow-sm flex items-center justify-center">
                <img 
                  src="/nexi-therapist.png" 
                  alt="Dr.Nexi" 
                  className="w-full h-full object-contain"
                />
              </div>
              <div className="bg-slate-800/90 border border-white/10 text-slate-400 rounded-2xl rounded-tl-sm px-4 py-3 flex items-center gap-1.5 shadow-lg">
                <div className="w-2 h-2 bg-blue-400 rounded-full animate-bounce"></div>
                <div className="w-2 h-2 bg-blue-400 rounded-full animate-bounce delay-100"></div>
                <div className="w-2 h-2 bg-blue-400 rounded-full animate-bounce delay-200"></div>
              </div>
            </div>
          )}
          <div ref={chatEndRef} />
        </div>

        {/* Chat Input (Voice) */}
        <div className="py-4 px-6 bg-white/5 border-t border-white/10 flex flex-col items-center justify-center">
          <button
            onMouseDown={startRecording}
            onMouseUp={stopRecording}
            onTouchStart={startRecording}
            onTouchEnd={stopRecording}
            disabled={isProcessing}
            className={`w-[68px] h-[68px] rounded-full flex items-center justify-center shadow-xl transition-all duration-300 ${
              isRecording 
                ? 'bg-red-500 scale-105 shadow-red-500/50 animate-pulse' 
                : 'bg-blue-600 hover:bg-blue-500 shadow-blue-600/30 hover:scale-105 disabled:opacity-50 disabled:hover:scale-100'
            }`}
          >
            <Mic size={28} className="text-white" />
          </button>
          <p className="mt-2.5 text-xs md:text-sm font-medium text-slate-400 select-none tracking-wide">
            {isRecording ? "Listening... Release to send." : "Hold to Talk"}
          </p>
        </div>
      </div>

      {/* Right Column: Telemetry & Feed */}
      <div className="w-full flex flex-col gap-5 h-auto lg:h-full">
        
        {/* Live Risk Score Panel */}
        <div className="glass-panel p-5 rounded-3xl border border-white/10 flex flex-col shadow-xl shrink-0">
          <div className="flex items-center gap-2.5 pb-3 border-b border-white/10 mb-2">
            <Activity className="text-blue-400" size={18} />
            <h3 className="font-bold text-sm md:text-base text-white">Live Telemetry</h3>
          </div>

          <div className="flex flex-col items-center justify-center py-2.5 my-auto">
            <div className="relative w-28 h-28 flex items-center justify-center">
              <svg viewBox="0 0 128 128" className="absolute w-full h-full transform -rotate-90">
                <circle cx="64" cy="64" r="56" fill="none" stroke="currentColor" strokeWidth="8" className="text-white/10" />
                <circle 
                  cx="64" cy="64" r="56" fill="none" stroke="currentColor" strokeWidth="8" 
                  strokeDasharray={`${(riskData.score / 100) * 351} 351`}
                  className={`transition-all duration-1000 ${riskData.score > 60 ? 'text-red-500' : (riskData.score > 30 ? 'text-orange-500' : 'text-emerald-500')}`}
                />
              </svg>
              <span className="text-3xl font-bold font-display">{riskData.score}</span>
            </div>
            <span className={`mt-2.5 px-3 py-0.5 rounded-full text-xs font-semibold border ${
              riskData.score > 60 ? 'bg-red-500/20 text-red-400 border-red-500/30' : (riskData.score > 30 ? 'bg-orange-500/20 text-orange-400 border-orange-500/30' : 'bg-emerald-500/20 text-emerald-400 border-emerald-500/30')
            }`}>
              {riskData.level} Risk
            </span>
          </div>

          {riskData.score > 80 && (
            <div className="mt-3 p-3 bg-red-500/10 border border-red-500/20 rounded-xl flex items-start gap-2.5">
              <AlertTriangle className="text-red-400 shrink-0" size={16} />
              <p className="text-xs text-red-200">Critical distress indicators detected via fusion engine.</p>
            </div>
          )}

          {safetyState && safetyState.critical_safety_triggered && (
            <div className="mt-3 p-3 bg-purple-500/10 border border-purple-500/20 rounded-xl flex items-start gap-2.5">
              <AlertTriangle className="text-purple-400 shrink-0" size={16} />
              <div>
                <p className="text-xs text-purple-200 font-bold">Safety Event Logged</p>
                <p className="text-xs text-purple-200 mt-0.5">Events: {safetyState.safety_event_count}</p>
                <p className="text-[10px] text-purple-300 mt-0.5 opacity-70">Secured via Server-Side State</p>
              </div>
            </div>
          )}
        </div>

        {/* Camera Feed */}
        <div className="glass-panel p-5 rounded-3xl border border-white/10 flex-1 flex flex-col shadow-xl overflow-hidden min-h-[200px]">
          <div className="flex items-center gap-2.5 pb-3 border-b border-white/10 mb-3">
            <Camera className="text-purple-400" size={18} />
            <h3 className="font-bold text-sm md:text-base text-white">Observation Feed</h3>
          </div>
          <div className="flex-1 w-full bg-black/90 rounded-2xl overflow-hidden relative border border-white/10 shadow-inner flex items-center justify-center min-h-[130px]">
            <video ref={videoRef} autoPlay playsInline muted className="absolute inset-0 w-full h-full object-cover -scale-x-100"></video>
            <canvas ref={canvasRef} className="hidden"></canvas>
            {isRecording && (
              <div className="absolute top-2.5 right-2.5 flex items-center gap-1.5 px-2.5 py-1 bg-black/60 backdrop-blur-md rounded-full border border-red-500/30">
                <div className="w-2 h-2 rounded-full bg-red-500 animate-pulse"></div>
                <span className="text-[10px] font-bold text-red-200 tracking-wider uppercase">REC</span>
              </div>
            )}
          </div>
        </div>

      </div>
    </div>
  );
}
