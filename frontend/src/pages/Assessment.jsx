import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowRight, ArrowLeft, AlertCircle, Loader2 } from 'lucide-react';
import VoiceRecorder from '../components/VoiceRecorder';
import WebcamCapture from '../components/WebcamCapture';
import TextInput from '../components/TextInput';
import { analysisService, assessmentService } from '../services/api';

export default function Assessment() {
  const [step, setStep] = useState(1);
  const [isProcessing, setIsProcessing] = useState(false);
  const [errorMessage, setErrorMessage] = useState('');
  const navigate = useNavigate();

  // Payloads tracking state
  const [voiceBlob, setVoiceBlob] = useState(null);
  const [faceBlob, setFaceBlob] = useState(null);
  const [textInput, setTextInput] = useState('');

  const isCurrentInputValid = 
    (step === 1 && !!voiceBlob) ||
    (step === 2 && !!faceBlob) ||
    (step === 3 && !!textInput && textInput.trim().length > 0);

  const validateCurrentStep = () => {
    if (step === 1) {
      if (!voiceBlob) {
        setErrorMessage('Please record your voice response before continuing.');
        return false;
      }
    } else if (step === 2) {
      if (!faceBlob) {
        setErrorMessage('Please capture your facial snapshot before continuing.');
        return false;
      }
    } else if (step === 3) {
      if (!textInput || !textInput.trim()) {
        setErrorMessage('Please write your journal entry before completing the assessment.');
        return false;
      }
    }
    setErrorMessage('');
    return true;
  };

  const submitAssessment = async () => {
    setIsProcessing(true);
    try {
      let v_score = null;
      let t_score = null;
      let e_score = null;
      let transcript = "No audio transcribed.";

      // --- STAGE 1: VOICE + WHISPER TRANSLATION ---
      if (voiceBlob) {
        try {
          // Transcribe audio first to get the transcript
          const tRes = await analysisService.transcribeAudio(voiceBlob);
          transcript = tRes.data.text || transcript;
          
          // Extract acoustics, passing the transcript to improve speech rate estimation
          const vRes = await analysisService.analyzeVoice(voiceBlob, tRes.data.text || "");
          
          if (vRes.data && vRes.data.risk_score !== undefined) {
            v_score = vRes.data.risk_score;
          } else {
            v_score = null;
          }
          
          // Auto-run text analysis on transcript if no manual override exists
          if (!textInput && transcript !== "No audio transcribed.") {
            try {
              const sentRes = await analysisService.analyzeText(transcript);
              const negScore = sentRes.data.confidence_scores?.Negative || 0;
              t_score = negScore * 100;
            } catch (err) {
              console.warn("Text analysis on transcript failed:", err);
            }
          }
        } catch (err) {
          console.warn("Voice processing failed:", err);
          // transcript remains default, v_score remains null
        }
      }

      // --- STAGE 2: FACIAL EMOTION ---
      if (faceBlob) {
        try {
          const eRes = await analysisService.analyzeEmotion(faceBlob);
          // Backend DeepFace returns 0-100 scale for emotions. Sum negative emotions.
          const scores = eRes.data.confidence_scores;
          if (scores) {
            e_score = (scores.Sad || 0) + (scores.Fear || 0) + (scores.Angry || 0);
            e_score = Math.min(e_score, 100);
          } else {
            e_score = eRes.data.negative_percentage || null;
          }
        } catch (err) {
          console.warn("Emotion processing failed:", err);
        }
      }

      // --- STAGE 3: TEXT OVERRIDE ---
      if (textInput) {
        transcript = textInput; // Use manual text for report
        try {
          const sentRes = await analysisService.analyzeText(textInput);
          const negScore = sentRes.data.confidence_scores?.Negative || 0;
          t_score = negScore * 100;
        } catch (err) {
          console.warn("Text override processing failed:", err);
        }
      }

      // --- STAGE 4: FUSION ENGINE ---
      const fusePayload = { 
        voice_risk_score: v_score, 
        text_risk_score: t_score, 
        emotion_risk_score: e_score,
        transcript_text: transcript 
      };
      const fuseRes = await assessmentService.fuse(fusePayload);
      const finalData = fuseRes.data;

      // --- STAGE 5: SAVE TO MONGODB ---
      const savePayload = {
        voice_score: v_score,
        text_score: t_score,
        emotion_score: e_score,
        final_score: finalData.final_score,
        risk_level: finalData.risk_level
      };
      const saveRes = await assessmentService.save(savePayload);

      // Successfully processed. Navigate to results with payload state block
      navigate('/results', { 
        state: { 
          assessment_id: saveRes.data.assessment_id,
          final_score: finalData.final_score, 
          risk_level: finalData.risk_level, 
          explanation: finalData.explanation,
          transcript: transcript,
          modality_breakdown: finalData.modality_breakdown
        } 
      });

    } catch (err) {
      console.error("Multimodal assessment failed:", err);
      alert("An error occurred connecting to the ML services. Please check the terminal.");
    } finally {
      setIsProcessing(false);
    }
  };

  const handleNext = () => {
    if (!validateCurrentStep()) {
      return;
    }
    if (step < 3) {
      setStep(step + 1);
      setErrorMessage('');
    } else {
      submitAssessment();
    }
  };

  const handleBack = () => {
    if (step > 1 && !isProcessing) {
      setStep(step - 1);
      setErrorMessage('');
    }
  };

  return (
    <div className="min-h-[calc(100vh-5rem)] w-full flex flex-col items-center justify-center px-4 sm:px-6 py-6 select-none">
      <div className="flex items-center justify-center w-full max-w-4xl lg:max-w-5xl gap-3 sm:gap-6 md:gap-8">
        
        {/* Left Side: Back Arrow Button (only visible when step > 1) */}
        <div className="w-12 sm:w-16 flex items-center justify-center flex-shrink-0">
          {step > 1 ? (
            <button 
              type="button"
              disabled={isProcessing}
              onClick={handleBack} 
              title="Previous Step"
              className="w-12 h-12 sm:w-16 sm:h-16 rounded-full bg-slate-900/80 hover:bg-slate-800 text-slate-300 hover:text-white border border-white/15 flex items-center justify-center shadow-xl hover:scale-110 active:scale-95 transition-all duration-200 disabled:opacity-40 disabled:cursor-not-allowed group backdrop-blur-md cursor-pointer"
            >
              <ArrowLeft size={26} className="group-hover:-translate-x-0.5 transition-transform" />
            </button>
          ) : (
            <div className="w-12 sm:w-16" /> /* Invisible placeholder to keep card centered */
          )}
        </div>

        {/* Center: Main Assessment Card Box */}
        <div className="glass-panel p-6 sm:p-8 md:p-10 pt-7 sm:pt-9 md:pt-11 rounded-3xl w-full max-w-2xl lg:max-w-3xl mx-auto shadow-2xl relative overflow-hidden backdrop-blur-xl border border-white/15 flex-1">
          
          {/* Top Edge Flush 3-Segment Progress Indicator */}
          <div className="absolute top-0 left-0 right-0 grid grid-cols-3 gap-1.5 h-1.5 sm:h-2 z-10 bg-slate-950/60 border-b border-white/5">
            {[1, 2, 3].map((s) => (
              <div 
                key={s} 
                className="h-full bg-white/10 overflow-hidden"
              >
                <div 
                  className={`h-full transition-all duration-500 ease-out ${
                    s <= step 
                      ? 'w-full bg-gradient-to-r from-blue-500 via-indigo-500 to-teal-400 shadow-[0_0_12px_rgba(59,130,246,0.6)]' 
                      : 'w-0 bg-transparent'
                  }`}
                />
              </div>
            ))}
          </div>

          {/* Processing Overlay with Lottie Animation */}
          {isProcessing && (
            <div className="absolute inset-0 z-50 flex flex-col items-center justify-center bg-[#0f172a]/95 backdrop-blur-md">
              <div className="w-[240px] h-[240px] drop-shadow-[0_0_20px_rgba(59,130,246,0.2)]">
                <lottie-player src="/breathing_monkey.json" background="transparent" speed="1" loop autoplay></lottie-player>
              </div>
              <h3 className="text-xl font-semibold text-blue-300 mt-2 tracking-widest uppercase animate-pulse">
                Analyzing Your Responses...
              </h3>
              <p className="text-slate-400 text-xs sm:text-sm mt-1">Please wait while Nexi generates your wellness report.</p>
            </div>
          )}

          {/* Card Header */}
          <div className="mb-6 border-b border-white/10 pb-4">
            <h2 className="text-2xl sm:text-3xl font-bold tracking-tight">New Assessment</h2>
          </div>

          {/* Validation Error Message Banner */}
          {errorMessage && (
            <div className="mb-4 flex items-center justify-center gap-2 px-4 py-2.5 rounded-xl bg-rose-500/15 border border-rose-500/30 text-rose-300 text-xs sm:text-sm font-medium animate-in fade-in slide-in-from-top-1 duration-200">
              <AlertCircle size={18} className="text-rose-400 flex-shrink-0 animate-pulse" />
              <span>{errorMessage}</span>
            </div>
          )}

          {/* Active Step Content */}
          <div className="flex flex-col items-center justify-center text-center w-full">
            {step === 1 && (
              <div className="animate-in fade-in duration-300 w-full">
                <h3 className="text-lg sm:text-xl font-semibold mb-1.5 text-blue-400">Voice Check-in</h3>
                <p className="text-slate-400 mb-5 text-xs sm:text-sm max-w-lg mx-auto">Speak naturally for a few moments about how you've been feeling recently.</p>
                <VoiceRecorder onAudioReady={(blob) => { setVoiceBlob(blob); if (blob) setErrorMessage(''); }} />
              </div>
            )}
            {step === 2 && (
              <div className="animate-in fade-in duration-300 w-full">
                <h3 className="text-lg sm:text-xl font-semibold mb-1.5 text-purple-400">Facial Expression</h3>
                <p className="text-slate-400 mb-5 text-xs sm:text-sm max-w-lg mx-auto">Look comfortably at the camera in good lighting and capture your photo.</p>
                <WebcamCapture onImageReady={(blob) => { setFaceBlob(blob); if (blob) setErrorMessage(''); }} />
              </div>
            )}
            {step === 3 && (
              <div className="animate-in fade-in duration-300 w-full">
                <h3 className="text-lg sm:text-xl font-semibold mb-1.5 text-emerald-400">Write Your Thoughts</h3>
                <p className="text-slate-400 mb-5 text-xs sm:text-sm max-w-lg mx-auto">Share a few thoughts in writing about what's on your mind today.</p>
                <TextInput value={textInput} onChange={(val) => { setTextInput(val); if (val && val.trim()) setErrorMessage(''); }} />
              </div>
            )}
          </div>
        </div>

        {/* Right Side: Next Arrow Button */}
        <div className="w-12 sm:w-16 flex items-center justify-center flex-shrink-0">
          <button 
            type="button"
            disabled={isProcessing}
            onClick={handleNext} 
            title={step === 3 ? "Generate Final Report" : "Continue to Next Step"}
            className={`w-12 h-12 sm:w-16 sm:h-16 rounded-full flex items-center justify-center shadow-2xl transition-all duration-300 group backdrop-blur-md cursor-pointer ${
              isCurrentInputValid
                ? step === 3
                  ? 'bg-gradient-to-r from-emerald-500 to-teal-500 hover:from-emerald-400 hover:to-teal-400 text-white shadow-emerald-500/30 hover:scale-110 active:scale-95 ring-2 ring-emerald-400/50'
                  : 'bg-blue-600 hover:bg-blue-500 text-white shadow-blue-500/30 hover:scale-110 active:scale-95 ring-2 ring-blue-400/50'
                : 'bg-slate-800/80 hover:bg-slate-700/80 text-slate-400 hover:text-slate-200 border border-white/15 hover:scale-105 active:scale-95'
            }`}
          >
            {isProcessing ? (
              <Loader2 size={26} className="animate-spin text-white" />
            ) : (
              <ArrowRight size={26} className="group-hover:translate-x-0.5 transition-transform" />
            )}
          </button>
        </div>

      </div>
    </div>
  );
}
