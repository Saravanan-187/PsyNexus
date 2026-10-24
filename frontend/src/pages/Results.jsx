import React, { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { Download, ChevronLeft, Loader2 } from 'lucide-react';
import ScoreCard from '../components/ScoreCard';
import { assessmentService } from '../services/api';

export default function Results() {
  const location = useLocation();
  const data = location.state || {};
  const [downloading, setDownloading] = useState(false);

  const handleDownload = async () => {
    setDownloading(true);
    try {
      await assessmentService.downloadReport(data);
    } catch (err) {
      console.error("Failed to download PDF", err);
      alert("Error generating the secure PDF report.");
    } finally {
      setDownloading(false);
    }
  };

  // Safe fallback values 
  const score = data.final_score || 0;
  const riskLevel = data.risk_level || 'Unknown';
  const explanation = data.explanation || 'No data available. Please complete a new assessment.';

  // Render dynamic background glow
  let glowColor = 'bg-emerald-500/20';
  if (riskLevel === 'Moderate') glowColor = 'bg-orange-500/20';
  if (riskLevel === 'High') glowColor = 'bg-red-500/20';

  return (
    <div className="min-h-screen p-8 max-w-4xl mx-auto flex flex-col items-center py-20">
      <div className="w-full mb-6">
        <Link to="/dashboard" className="flex items-center gap-2 text-slate-400 hover:text-white transition-colors">
          <ChevronLeft size={20} /> Back to Dashboard
        </Link>
      </div>

      <div className="glass-panel p-12 rounded-3xl w-full text-center relative overflow-hidden shadow-2xl">
        
        {/* Downloading Overlay with Lottie Animation */}
        {downloading && (
          <div className="absolute inset-0 z-50 flex flex-col items-center justify-center bg-[#0f172a]/95 backdrop-blur-md">
            <div className="w-[300px] h-[300px] drop-shadow-[0_0_20px_rgba(59,130,246,0.2)]">
              <lottie-player src="/breathing_monkey.json" background="transparent" speed="1" loop autoplay></lottie-player>
            </div>
            <h3 className="text-xl font-semibold text-purple-400 mt-4 tracking-widest uppercase animate-pulse">
              Compiling Secure PDF...
            </h3>
            <p className="text-slate-400 mt-2">Generating and encrypting your clinical report.</p>
          </div>
        )}

        <div className={`absolute top-0 left-1/2 -translate-x-1/2 w-full h-32 blur-[70px] ${glowColor}`}></div>

        <h2 className="text-3xl font-bold mb-2">Assessment Complete</h2>
        <p className="text-slate-400 mb-6 z-10 relative">Here is your multimodal mental wellness analysis.</p>

        <div className="flex justify-center my-3 mb-10 sm:mb-12">
          <ScoreCard score={score} riskLevel={riskLevel} />
        </div>

        <div className="max-w-2xl mx-auto p-8 bg-black/20 rounded-2xl border border-white/10 mb-10 shadow-inner">
          <h3 className="text-xl font-semibold mb-4 text-blue-300">Nexi's Diagnostic Explanation</h3>
          <p className="text-slate-300 leading-relaxed text-lg">
            {explanation}
          </p>
        </div>

        <div className="flex flex-col sm:flex-row gap-4 justify-center">
          <button 
            onClick={handleDownload}
            disabled={downloading || !data.assessment_id}
            className="flex items-center justify-center gap-2 px-10 py-4 bg-gradient-to-r from-blue-600 to-purple-600 rounded-xl font-bold hover:opacity-90 transition-opacity shadow-xl shadow-blue-500/20 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {downloading ? <Loader2 className="animate-spin" size={24} /> : <Download size={24} />} 
            {downloading ? 'Compiling Secure PDF...' : 'Download Full Clinical PDF'}
          </button>
        </div>
      </div>
    </div>
  );
}
