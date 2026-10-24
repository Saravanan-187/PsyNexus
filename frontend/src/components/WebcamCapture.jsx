import React, { useRef, useState, useEffect } from 'react';
import { Camera, RefreshCw } from 'lucide-react';

export default function WebcamCapture({ onImageReady }) {
  const videoRef = useRef(null);
  const canvasRef = useRef(null);
  const streamRef = useRef(null); // Use a ref to track the stream without triggering re-renders
  const [imageCaptured, setImageCaptured] = useState(null);

  const startCamera = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: true });
      streamRef.current = stream;
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
      }
    } catch (err) {
      console.error("Camera access denied:", err);
      alert("Camera access is required for facial emotion analysis.");
    }
  };

  useEffect(() => {
    startCamera();
    return () => {
      // Hardware cleanup when component unmounts using the ref
      if (streamRef.current) {
        streamRef.current.getTracks().forEach(track => track.stop());
      }
    };
  }, []); // Empty dependency array prevents infinite loop

  const capturePhoto = () => {
    if (videoRef.current && canvasRef.current) {
      const video = videoRef.current;
      const canvas = canvasRef.current;
      canvas.width = video.videoWidth;
      canvas.height = video.videoHeight;
      const ctx = canvas.getContext('2d');
      ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
      
      // Convert canvas to a file blob
      canvas.toBlob((blob) => {
        const url = URL.createObjectURL(blob);
        setImageCaptured(url);
        if (onImageReady) onImageReady(blob);
        
        // Explicitly turn off the webcam IMMEDIATELY after capture to save battery
        if (streamRef.current) {
          streamRef.current.getTracks().forEach(track => track.stop());
        }
      }, 'image/jpeg');
    }
  };

  const retakePhoto = () => {
    setImageCaptured(null);
    if (onImageReady) onImageReady(null);
    startCamera(); // Restart stream
  };

  return (
    <div className="flex flex-col items-center justify-center p-5 sm:p-6 bg-white/5 rounded-2xl border border-white/10 w-full max-w-xl mx-auto shadow-lg">
      <div className="relative w-full aspect-video max-h-[260px] sm:max-h-[300px] bg-black rounded-xl overflow-hidden mb-4 border border-white/10 shadow-inner">
        {!imageCaptured ? (
          <video ref={videoRef} autoPlay playsInline muted className="w-full h-full object-cover -scale-x-100"></video>
        ) : (
          <img src={imageCaptured} alt="Captured face" className="w-full h-full object-cover -scale-x-100" />
        )}
        {/* Hidden canvas used exclusively for taking the picture snapshot */}
        <canvas ref={canvasRef} className="hidden"></canvas>
      </div>

      {!imageCaptured ? (
        <button 
          type="button"
          onClick={capturePhoto} 
          className="flex items-center gap-2 px-7 py-2.5 bg-purple-600 hover:bg-purple-500 text-white rounded-full font-semibold transition-all shadow-lg shadow-purple-600/30 text-sm hover:scale-105 active:scale-95 cursor-pointer"
        >
          <Camera size={18}/> Capture
        </button>
      ) : (
        <div className="flex items-center justify-between w-full px-2">
          <span className="text-xs sm:text-sm text-emerald-400 font-medium flex items-center gap-1.5">
            ✓ Face snapshot ready
          </span>
          <button 
            type="button"
            onClick={retakePhoto} 
            className="flex items-center gap-1.5 px-4 py-1.5 bg-white/10 hover:bg-white/20 text-white rounded-full font-medium transition-all border border-white/10 text-xs sm:text-sm cursor-pointer"
          >
            <RefreshCw size={14}/> Retake
          </button>
        </div>
      )}
    </div>
  );
}
