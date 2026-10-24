import React, { useState, useRef } from 'react';
import { Mic, Square, Trash2 } from 'lucide-react';

// WAV encoder helper function
function audioBufferToWav(buffer) {
  let numOfChan = buffer.numberOfChannels,
      length = buffer.length * numOfChan * 2 + 44,
      bufferArray = new ArrayBuffer(length),
      view = new DataView(bufferArray),
      channels = [], i, sample,
      offset = 0,
      pos = 0;

  function setUint16(data) {
    view.setUint16(offset, data, true);
    offset += 2;
  }

  function setUint32(data) {
    view.setUint32(offset, data, true);
    offset += 4;
  }

  setUint32(0x46464952);                         // "RIFF"
  setUint32(length - 8);                         // file length - 8
  setUint32(0x45564157);                         // "WAVE"

  setUint32(0x20746d66);                         // "fmt " chunk
  setUint32(16);                                 // length = 16
  setUint16(1);                                  // PCM (uncompressed)
  setUint16(numOfChan);
  setUint32(buffer.sampleRate);
  setUint32(buffer.sampleRate * 2 * numOfChan);  // avg. bytes/sec
  setUint16(numOfChan * 2);                      // block-align
  setUint16(16);                                 // 16-bit (hardcoded in this impl)

  setUint32(0x61746164);                         // "data" - chunk
  setUint32(length - pos - 4);                   // chunk length

  for(i = 0; i < buffer.numberOfChannels; i++)
    channels.push(buffer.getChannelData(i));

  while(pos < buffer.length) {
    for(i = 0; i < numOfChan; i++) {             // interleave channels
      sample = Math.max(-1, Math.min(1, channels[i][pos])); // clamp
      sample = (0.5 + sample < 0 ? sample * 32768 : sample * 32767)|0; // scale to 16-bit signed int
      view.setInt16(offset, sample, true);          // write 16-bit sample
      offset += 2;
    }
    pos++;
  }

  return new Blob([bufferArray], {type: "audio/wav"});
}

export default function VoiceRecorder({ onAudioReady }) {
  const [isRecording, setIsRecording] = useState(false);
  const [audioURL, setAudioURL] = useState(null);
  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ 
        audio: {
          channelCount: 1,
          echoCancellation: true,
          noiseSuppression: true,
          autoGainControl: true,
        }
      });
      mediaRecorderRef.current = new MediaRecorder(stream);
      audioChunksRef.current = [];

      mediaRecorderRef.current.ondataavailable = (e) => {
        if (e.data.size > 0) audioChunksRef.current.push(e.data);
      };

      mediaRecorderRef.current.onstop = async () => {
        // Create the raw browser blob (usually webm/ogg)
        const rawBlob = new Blob(audioChunksRef.current);
        
        // Convert to true PCM WAV using AudioContext
        const arrayBuffer = await rawBlob.arrayBuffer();
        const audioContext = new (window.AudioContext || window.webkitAudioContext)();
        const audioBuffer = await audioContext.decodeAudioData(arrayBuffer);
        const trueWavBlob = audioBufferToWav(audioBuffer);

        const url = URL.createObjectURL(trueWavBlob);
        setAudioURL(url);
        if (onAudioReady) onAudioReady(trueWavBlob);
      };

      mediaRecorderRef.current.start();
      setIsRecording(true);
    } catch (err) {
      console.error("Error accessing microphone:", err);
      alert("Microphone access is required for voice analysis.");
    }
  };

  const stopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
      // Ensure we release the mic hardware
      mediaRecorderRef.current.stream.getTracks().forEach(track => track.stop());
    }
  };

  const discardAudio = () => {
    setAudioURL(null);
    if (onAudioReady) onAudioReady(null);
  };

  return (
    <div className="flex flex-col items-center justify-center p-5 sm:p-6 bg-white/5 rounded-2xl border border-white/10 w-full max-w-xl mx-auto shadow-lg">
      {/* Animated Audio Visualizer */}
      <div className="w-full h-16 sm:h-20 flex items-center justify-center gap-1.5 mb-5 px-4">
        {[...Array(32)].map((_, i) => (
          <div 
            key={i} 
            className={`w-1.5 sm:w-2 rounded-full transition-all duration-200 ${
              isRecording 
                ? 'bg-blue-400 animate-pulse' 
                : audioURL 
                  ? 'bg-emerald-500/80 h-4' 
                  : 'bg-slate-700/80 h-2.5'
            }`}
            style={isRecording ? { height: `${Math.max(20, Math.random() * 100)}%`, animationDelay: `${i * 0.04}s` } : {}}
          ></div>
        ))}
      </div>

      {!audioURL ? (
        <div className="flex flex-col items-center gap-2.5">
          <button
            type="button"
            onClick={isRecording ? stopRecording : startRecording}
            className={`flex items-center gap-2.5 px-7 py-3 rounded-full font-semibold transition-all shadow-xl text-sm sm:text-base cursor-pointer ${
              isRecording 
                ? 'bg-red-500/20 text-red-400 border border-red-500/50 hover:bg-red-500/30 shadow-red-500/20 animate-pulse' 
                : 'bg-blue-600 text-white hover:bg-blue-500 shadow-blue-600/30 hover:scale-105 active:scale-95'
            }`}
          >
            {isRecording ? <><Square size={18} fill="currentColor"/> Stop Recording</> : <><Mic size={18}/> Start Recording</>}
          </button>
          {isRecording && (
            <span className="text-xs text-red-400 mt-1 animate-pulse">
              Recording active • Speak naturally
            </span>
          )}
        </div>
      ) : (
        <div className="flex flex-col items-center gap-3 w-full">
          <audio src={audioURL} controls className="w-full glass-panel rounded-full h-10" />
          <div className="flex items-center justify-between w-full px-2 mt-1">
            <span className="text-xs sm:text-sm text-emerald-400 font-medium flex items-center gap-1.5">
              ✓ Voice sample ready
            </span>
            <button 
              type="button"
              onClick={discardAudio} 
              className="flex items-center gap-1.5 text-slate-400 hover:text-red-400 transition-colors text-xs sm:text-sm font-medium cursor-pointer"
            >
              <Trash2 size={15}/> Retake
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
