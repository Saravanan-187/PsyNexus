import React, { useEffect, useRef, useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { Mic, FileText, Smile, Meh, Frown, Angry, Atom, Activity, Shield, Lock, ArrowRight, FileCheck, LockKeyhole } from 'lucide-react';
import BrainIcon from '../components/BrainIcon';
import FusionEngineIcon from '../components/FusionEngineIcon';

export default function Home() {
  const isLoggedIn = !!localStorage.getItem('token');
  const monkeyRef = useRef(null);
  const [monkeyInView, setMonkeyInView] = useState(false);
  const location = useLocation();

  useEffect(() => {
    if (location.hash) {
      const id = location.hash.replace('#', '');
      const scrollToSection = () => {
        const el = document.getElementById(id);
        if (el) {
          el.scrollIntoView({ behavior: 'smooth' });
          return true;
        }
        return false;
      };

      scrollToSection();
      const timer = setTimeout(scrollToSection, 100);
      return () => clearTimeout(timer);
    } else {
      window.scrollTo({ top: 0, behavior: 'instant' });
    }
  }, [location.pathname, location.hash]);

  useEffect(() => {
    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting) {
          setMonkeyInView(true);
          observer.disconnect();
        }
      },
      { threshold: 0.3 }
    );

    if (monkeyRef.current) {
      observer.observe(monkeyRef.current);
    }

    return () => observer.disconnect();
  }, []);

  return (
    <div className="min-h-screen flex flex-col relative">
      {/* Background glowing orbs */}
      <div className="absolute -top-32 left-1/4 w-96 h-96 bg-blue-500/20 rounded-full blur-[120px] pointer-events-none"></div>
      <div className="absolute top-1/2 right-1/4 w-96 h-96 bg-purple-500/20 rounded-full blur-[120px] pointer-events-none"></div>

      {/* 1. HERO SECTION */}
      <section className="relative z-10 flex flex-col items-center justify-center text-center px-4 py-20 min-h-[70vh]">
        <h2 className="text-xs md:text-sm font-semibold tracking-widest text-slate-400 uppercase mb-4 mt-6 font-display">
          ONE MIND. MULTIPLE SIGNALS.
        </h2>
        <h1 className="text-6xl md:text-8xl font-bold mb-6 pb-4 tracking-tight text-gradient drop-shadow-sm font-display leading-tight">
          PsyNexus
        </h1>
        <p className="text-lg md:text-xl text-slate-300 mb-10 max-w-xl mx-auto font-light">
          Adaptive multimodal AI for proactive mental wellness.
        </p>

        <div className="flex flex-col sm:flex-row gap-4 justify-center">
          <Link
            to={isLoggedIn ? "/assessment" : "/login"}
            className="group flex items-center gap-2 px-8 py-4 bg-gradient-to-r from-blue-600 to-purple-600 rounded-full text-lg font-semibold hover:scale-105 transition-all shadow-[0_0_40px_rgba(59,130,246,0.4)]"
          >
            Start Assessment
            <ArrowRight className="w-5 h-5 group-hover:translate-x-1 transition-transform" />
          </Link>
        </div>
      </section>

      <div className="backdrop-blur-sm bg-transparent">
        {/* 2. THREE MODALITIES */}
        <section className="relative z-10 px-4 py-24 max-w-7xl mx-auto w-full">
          <div className="text-center mb-16">
            <h2 className="text-3xl md:text-5xl font-bold tracking-tight">Three Modalities</h2>
            <div className="w-24 h-1 bg-gradient-to-r from-blue-500 to-purple-500 mx-auto mt-6 rounded-full"></div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 lg:gap-8 items-stretch">
            {/* Voice Analysis */}
            <div className="relative group rounded-2xl bg-gradient-to-b from-blue-950/25 via-slate-900/60 to-slate-950/80 border border-blue-500/20 hover:border-blue-500/40 p-8 flex flex-col items-center text-center transition-all duration-300 ease-out hover:-translate-y-1 hover:shadow-[0_8px_30px_rgba(59,130,246,0.12)] backdrop-blur-sm">
              <div className="absolute inset-x-0 top-0 h-24 bg-gradient-to-b from-blue-500/5 to-transparent rounded-t-2xl pointer-events-none" />

              <div className="relative w-16 h-16 rounded-2xl bg-blue-500/10 border border-blue-500/20 flex items-center justify-center mb-6 group-hover:scale-105 group-hover:border-blue-500/30 transition-all duration-300">
                <div className="absolute inset-0 bg-blue-500/10 rounded-2xl blur-sm opacity-0 group-hover:opacity-100 transition-opacity duration-300" />
                <Mic className="w-8 h-8 text-blue-400 relative z-10" />
              </div>

              <h3 className="text-xl md:text-2xl font-bold text-white tracking-tight mb-3">
                Voice Analysis
              </h3>
              <p className="text-sm md:text-[15px] text-slate-300 leading-relaxed font-normal max-w-xs">
                Examines speech energy and estimated speaking pace to identify acoustic patterns.
              </p>
            </div>

            {/* Text Analysis */}
            <div className="relative group rounded-2xl bg-gradient-to-b from-purple-950/25 via-slate-900/60 to-slate-950/80 border border-purple-500/20 hover:border-purple-500/40 p-8 flex flex-col items-center text-center transition-all duration-300 ease-out hover:-translate-y-1 hover:shadow-[0_8px_30px_rgba(168,85,247,0.12)] backdrop-blur-sm">
              <div className="absolute inset-x-0 top-0 h-24 bg-gradient-to-b from-purple-500/5 to-transparent rounded-t-2xl pointer-events-none" />

              <div className="relative w-16 h-16 rounded-2xl bg-purple-500/10 border border-purple-500/20 flex items-center justify-center mb-6 group-hover:scale-105 group-hover:border-purple-500/30 transition-all duration-300">
                <div className="absolute inset-0 bg-purple-500/10 rounded-2xl blur-sm opacity-0 group-hover:opacity-100 transition-opacity duration-300" />
                <FileText className="w-8 h-8 text-purple-400 relative z-10" />
              </div>

              <h3 className="text-xl md:text-2xl font-bold text-white tracking-tight mb-3">
                Text Analysis
              </h3>
              <p className="text-sm md:text-[15px] text-slate-300 leading-relaxed font-normal max-w-xs">
                Analyzes typed responses and speech transcripts for sentiment and language cues.
              </p>
            </div>

            {/* Facial Emotion */}
            <div className="relative group rounded-2xl bg-gradient-to-b from-teal-950/25 via-slate-900/60 to-slate-950/80 border border-teal-500/20 hover:border-teal-500/40 p-8 flex flex-col items-center text-center transition-all duration-300 ease-out hover:-translate-y-1 hover:shadow-[0_8px_30px_rgba(20,184,166,0.12)] backdrop-blur-sm">
              <div className="absolute inset-x-0 top-0 h-24 bg-gradient-to-b from-teal-500/5 to-transparent rounded-t-2xl pointer-events-none" />

              <div className="relative w-16 h-16 rounded-2xl bg-teal-500/10 border border-teal-500/20 flex items-center justify-center mb-6 group-hover:scale-105 group-hover:border-teal-500/30 transition-all duration-300">
                <div className="absolute inset-0 bg-teal-500/10 rounded-2xl blur-sm opacity-0 group-hover:opacity-100 transition-opacity duration-300" />
                <div className="relative w-8 h-8 flex items-center justify-center z-10">
                  <Smile className="w-8 h-8 text-teal-400 opacity-0 pointer-events-none" />
                  <Smile className="w-8 h-8 text-teal-400 absolute inset-0 animate-emotion" style={{ animationDelay: '0s' }} />
                  <Meh className="w-8 h-8 text-teal-400 absolute inset-0 animate-emotion" style={{ animationDelay: '2s' }} />
                  <Frown className="w-8 h-8 text-teal-400 absolute inset-0 animate-emotion" style={{ animationDelay: '4s' }} />
                  <Angry className="w-8 h-8 text-teal-400 absolute inset-0 animate-emotion" style={{ animationDelay: '6s' }} />
                </div>
              </div>

              <h3 className="text-xl md:text-2xl font-bold text-white tracking-tight mb-3">
                Facial Emotion
              </h3>
              <p className="text-sm md:text-[15px] text-slate-300 leading-relaxed font-normal max-w-xs">
                Recognizes visible facial emotion patterns to provide additional behavioral context.
              </p>
            </div>
          </div>
        </section>

        {/* 3. HOW PSYNEXUS WORKS */}
        <section id="how-it-works" className="relative z-10 px-4 py-16 bg-slate-950/50 w-full border-y border-white/5 scroll-mt-24">
          <div className="max-w-5xl mx-auto">
            <div className="text-center mb-10">
              <h2 className="text-3xl md:text-5xl font-bold tracking-tight">How PsyNexus Works</h2>
              <p className="text-slate-400 mt-4 max-w-2xl mx-auto">A seamless pipeline analyzing multimodal inputs simultaneously.</p>
            </div>

            {/* Pure Vertical Neural Pipeline */}
            {/* Neural Flow Animation */}

            {/* DESKTOP LAYOUT (Left -> Right) */}
            <div className="relative w-full max-w-[1200px] mx-auto h-[450px] hidden lg:block py-4 mt-8 mb-10 overflow-visible">

              {/* SVG Background Connections */}
              <svg className="absolute inset-0 w-full h-full z-0 pointer-events-none" viewBox="0 0 100 100" preserveAspectRatio="none">
                <defs>
                  <linearGradient id="voice-grad-lr" x1="0" y1="0" x2="1" y2="1">
                    <stop offset="0%" stopColor="#3b82f6" stopOpacity="0.8" />
                    <stop offset="100%" stopColor="#8b5cf6" stopOpacity="0.2" />
                  </linearGradient>
                  <linearGradient id="text-grad-lr" x1="0" y1="0" x2="1" y2="0">
                    <stop offset="0%" stopColor="#a855f7" stopOpacity="0.8" />
                    <stop offset="100%" stopColor="#8b5cf6" stopOpacity="0.2" />
                  </linearGradient>
                  <linearGradient id="face-grad-lr" x1="0" y1="1" x2="1" y2="0">
                    <stop offset="0%" stopColor="#10b981" stopOpacity="0.8" />
                    <stop offset="100%" stopColor="#8b5cf6" stopOpacity="0.2" />
                  </linearGradient>
                  <linearGradient id="output-grad-lr" x1="0" y1="0" x2="1" y2="0">
                    <stop offset="0%" stopColor="#8b5cf6" stopOpacity="0.8" />
                    <stop offset="100%" stopColor="#6366f1" stopOpacity="0.3" />
                  </linearGradient>
                  <filter id="glow-svg-lr" x="-20%" y="-20%" width="140%" height="140%">
                    <feGaussianBlur stdDeviation="1.5" result="blur" />
                    <feComposite in="SourceGraphic" in2="blur" operator="over" />
                  </filter>
                </defs>

                {/* Base Lines */}
                <path d="M 16 20 C 33 20, 33 50, 43 50" fill="none" stroke="url(#voice-grad-lr)" strokeWidth="2" opacity="0.4" vectorEffect="non-scaling-stroke" />
                <path d="M 16 50 C 28 49.9, 38 50.1, 43 50" fill="none" stroke="url(#text-grad-lr)" strokeWidth="2" opacity="0.4" vectorEffect="non-scaling-stroke" />
                <path d="M 16 80 C 33 80, 33 50, 43 50" fill="none" stroke="url(#face-grad-lr)" strokeWidth="2" opacity="0.4" vectorEffect="non-scaling-stroke" />
                <path d="M 53 50 C 63 49.9, 68 50.1, 79 50" fill="none" stroke="url(#output-grad-lr)" strokeWidth="2" opacity="0.4" vectorEffect="non-scaling-stroke" />

                {/* Animated Data Streams */}
                <path d="M 16 20 C 33 20, 33 50, 43 50" fill="none" stroke="#60a5fa" strokeWidth="4" filter="url(#glow-svg-lr)" strokeDasharray="10 150" className="animate-data-stream" vectorEffect="non-scaling-stroke" />
                <path d="M 16 50 C 28 49.9, 38 50.1, 43 50" fill="none" stroke="#c084fc" strokeWidth="4" filter="url(#glow-svg-lr)" strokeDasharray="10 150" className="animate-data-stream" style={{ animationDelay: '0.8s' }} vectorEffect="non-scaling-stroke" />
                <path d="M 16 80 C 33 80, 33 50, 43 50" fill="none" stroke="#34d399" strokeWidth="4" filter="url(#glow-svg-lr)" strokeDasharray="10 150" className="animate-data-stream" style={{ animationDelay: '1.6s' }} vectorEffect="non-scaling-stroke" />
                <path d="M 53 50 C 63 49.9, 68 50.1, 79 50" fill="none" stroke="#818cf8" strokeWidth="5" filter="url(#glow-svg-lr)" strokeDasharray="20 200" className="animate-data-stream-fast" vectorEffect="non-scaling-stroke" />
              </svg>

              {/* 1. Voice Node (Top Left) */}
              <div className="absolute left-[13%] top-[20%] -translate-x-1/2 -translate-y-1/2 flex flex-col items-center z-10 animate-float-slow" style={{ animationDelay: '0s' }}>
                <div className="w-16 h-16 rounded-full border border-blue-500/50 bg-slate-900/80 backdrop-blur-md flex items-center justify-center relative group shadow-[0_0_30px_rgba(59,130,246,0.3)] hover:scale-110 transition-transform cursor-default">
                  <div className="absolute inset-0 bg-blue-500 rounded-full animate-ping opacity-20"></div>
                  <div className="absolute inset-1 bg-blue-400 rounded-full animate-pulse opacity-40"></div>
                  <Mic className="relative z-10 text-blue-400 w-6 h-6" />
                </div>
                <div className="absolute top-full mt-4 flex flex-col items-center w-32 pointer-events-none">
                  <div className="font-bold text-lg text-white">Voice</div>
                </div>
              </div>

              {/* 2. Text Node (Middle Left) */}
              <div className="absolute left-[13%] top-[50%] -translate-x-1/2 -translate-y-1/2 flex flex-col items-center z-10 animate-float-slow" style={{ animationDelay: '1s' }}>
                <div className="w-16 h-16 rounded-full border border-purple-500/50 bg-slate-900/80 backdrop-blur-md flex items-center justify-center relative group shadow-[0_0_30px_rgba(168,85,247,0.3)] overflow-hidden hover:scale-110 transition-transform cursor-default">
                  <div className="absolute top-0 left-0 w-full h-1 bg-purple-400 animate-scan shadow-[0_0_10px_#a855f7]"></div>
                  <FileText className="relative z-10 text-purple-400 w-6 h-6" />
                </div>
                <div className="absolute top-full mt-4 flex flex-col items-center w-32 pointer-events-none">
                  <div className="font-bold text-lg text-white">Text</div>
                </div>
              </div>

              {/* 3. Face Node (Bottom Left) */}
              <div className="absolute left-[13%] top-[80%] -translate-x-1/2 -translate-y-1/2 flex flex-col items-center z-10 animate-float-slow" style={{ animationDelay: '2s' }}>
                <div className="w-16 h-16 rounded-full border border-emerald-500/50 bg-slate-900/80 backdrop-blur-md flex items-center justify-center relative group shadow-[0_0_30px_rgba(16,185,129,0.3)] hover:scale-110 transition-transform cursor-default">
                  <div className="absolute inset-1 border border-emerald-400 rounded-full animate-pulse opacity-30"></div>
                  <div className="relative flex items-center justify-center w-full h-full">
                    <Smile className="text-emerald-400 w-6 h-6 opacity-0 pointer-events-none" />
                    <Smile className="text-emerald-400 w-6 h-6 absolute animate-emotion" style={{ animationDelay: '0s' }} />
                    <Meh className="text-emerald-400 w-6 h-6 absolute animate-emotion" style={{ animationDelay: '2s' }} />
                    <Frown className="text-emerald-400 w-6 h-6 absolute animate-emotion" style={{ animationDelay: '4s' }} />
                    <Angry className="text-emerald-400 w-6 h-6 absolute animate-emotion" style={{ animationDelay: '6s' }} />
                  </div>
                </div>
                <div className="absolute top-full mt-4 flex flex-col items-center w-32 pointer-events-none">
                  <div className="font-bold text-lg text-white">Face</div>
                </div>
              </div>

              {/* Center Core: Fusion Engine (Center) */}
              <div className="absolute left-[48%] top-[50%] -translate-x-1/2 -translate-y-1/2 z-10 flex flex-col items-center">
                <div className="w-28 h-28 lg:w-32 lg:h-32 rounded-full border border-purple-500/50 bg-slate-900/90 flex items-center justify-center shadow-[0_0_60px_rgba(168,85,247,0.3)] group hover:scale-105 transition-transform duration-500 relative cursor-default">
                  <div className="absolute inset-0 bg-gradient-to-br from-blue-500/20 to-purple-500/30 rounded-full blur-[10px]"></div>
                  <FusionEngineIcon className="relative z-10 w-20 h-20 text-purple-300 drop-shadow-[0_0_15px_rgba(168,85,247,0.8)]" />
                </div>
                <div className="absolute top-full mt-6 text-center w-40 pointer-events-none">
                  <h3 className="text-lg lg:text-xl font-bold text-white leading-tight">Fusion<br />Engine</h3>
                </div>
              </div>

              {/* Right Output: Understand the Mind (Right) */}
              <div className="absolute left-[83%] top-[50%] -translate-x-1/2 -translate-y-1/2 z-10 flex flex-col items-center">
                <div className="w-24 h-24 lg:w-28 lg:h-28 rounded-full border border-indigo-500/40 bg-slate-900/95 flex items-center justify-center shadow-[0_0_50px_rgba(99,102,241,0.3)] transform hover:scale-105 transition-transform duration-500 relative group cursor-default">
                  <div className="absolute inset-0 bg-indigo-500 rounded-full blur-xl opacity-20 group-hover:opacity-40 transition-opacity"></div>
                  <BrainIcon className="w-14 h-14 relative z-10" />
                </div>
                <div className="absolute top-full mt-6 text-center w-40 pointer-events-none">
                  <h3 className="text-lg lg:text-xl font-bold text-white leading-tight">Understand<br />the Mind</h3>
                </div>
              </div>
            </div>

            {/* MOBILE / TABLET LAYOUT (Stacked) */}
            <div className="w-full flex flex-col items-center gap-8 lg:hidden mt-10 mb-12 px-2">

              {/* Modalities Grid */}
              <div className="flex justify-center gap-6 sm:gap-12 w-full">
                {/* Voice */}
                <div className="flex flex-col items-center">
                  <div className="w-14 h-14 rounded-full border border-blue-500/50 bg-slate-900/80 flex items-center justify-center shadow-[0_0_20px_rgba(59,130,246,0.2)]">
                    <Mic className="text-blue-400 w-6 h-6" />
                  </div>
                  <div className="font-bold text-white text-sm mt-4">Voice</div>
                </div>

                {/* Text */}
                <div className="flex flex-col items-center">
                  <div className="w-14 h-14 rounded-full border border-purple-500/50 bg-slate-900/80 flex items-center justify-center shadow-[0_0_20px_rgba(168,85,247,0.2)] relative overflow-hidden">
                    <div className="absolute top-0 left-0 w-full h-1 bg-purple-400 animate-scan shadow-[0_0_10px_#a855f7]"></div>
                    <FileText className="text-purple-400 w-6 h-6" />
                  </div>
                  <div className="font-bold text-white text-sm mt-4">Text</div>
                </div>

                {/* Face */}
                <div className="flex flex-col items-center">
                  <div className="w-14 h-14 rounded-full border border-emerald-500/50 bg-slate-900/80 flex items-center justify-center shadow-[0_0_20px_rgba(16,185,129,0.2)] relative">
                    <div className="absolute inset-1 border border-emerald-400 rounded-full animate-pulse opacity-30"></div>
                    <div className="relative flex items-center justify-center w-full h-full">
                      <Smile className="text-emerald-400 w-5 h-5 opacity-0 pointer-events-none" />
                      <Smile className="text-emerald-400 w-5 h-5 absolute animate-emotion" style={{ animationDelay: '0s' }} />
                      <Meh className="text-emerald-400 w-5 h-5 absolute animate-emotion" style={{ animationDelay: '2s' }} />
                      <Frown className="text-emerald-400 w-5 h-5 absolute animate-emotion" style={{ animationDelay: '4s' }} />
                      <Angry className="text-emerald-400 w-5 h-5 absolute animate-emotion" style={{ animationDelay: '6s' }} />
                    </div>
                  </div>
                  <div className="font-bold text-white text-sm mt-4">Face</div>
                </div>
              </div>

              {/* Converging Arrow Down */}
              <div className="w-0.5 h-12 bg-gradient-to-b from-purple-500/40 to-purple-500/80 relative overflow-hidden">
                <div className="absolute top-0 w-full h-1/2 bg-purple-400 blur-[1px] animate-flow-down"></div>
              </div>

              {/* Center Core */}
              <div className="flex flex-col items-center mt-2">
                <div className="w-24 h-24 rounded-full border border-purple-500/50 bg-slate-900/90 flex items-center justify-center shadow-[0_0_40px_rgba(168,85,247,0.3)]">
                  <FusionEngineIcon className="w-16 h-16 text-purple-300 drop-shadow-[0_0_15px_rgba(168,85,247,0.8)]" />
                </div>
                <h3 className="text-2xl font-bold text-white text-center mt-5">Fusion Engine</h3>
                <div className="w-0.5 h-12 bg-gradient-to-b from-purple-500/80 to-indigo-500/80 mt-6 relative overflow-hidden"><div className="absolute top-0 w-full h-1/2 bg-indigo-400 blur-[1px] animate-flow-down"></div></div>
              </div>

              {/* Output */}
              <div className="flex flex-col items-center mt-2">
                <div className="w-24 h-24 rounded-full border border-indigo-500/40 bg-slate-900/95 flex items-center justify-center shadow-[0_0_40px_rgba(99,102,241,0.3)] relative">
                  <BrainIcon className="w-14 h-14 relative z-10" />
                </div>
                <h3 className="text-2xl font-bold text-white text-center mt-5">Understand the Mind</h3>
              </div>

            </div>
          </div>
        </section>

        {/* 4. MEET NEXI AI THERAPIST */}
        <section className="relative z-10 px-4 py-24 max-w-7xl mx-auto w-full">
          <div className="text-center mb-16">
            <h2 className="text-3xl md:text-5xl font-bold tracking-tight">Meet Nexi AI Therapist</h2>
            <div className="w-24 h-1 bg-gradient-to-r from-blue-500 to-purple-500 mx-auto mt-6 rounded-full"></div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-12 items-center">
            {/* Left: Nexi Main Intro Image */}
            <div className="flex justify-center items-center relative group min-h-[400px] translate-x-8 md:translate-x-16 lg:translate-x-24">
              <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-80 h-80 bg-blue-500/10 rounded-full blur-[100px] -z-10 group-hover:bg-blue-500/20 transition-all duration-700 pointer-events-none"></div>
              <img
                ref={monkeyRef}
                src="/nexi-new.png"
                alt="Nexi AI Therapist"
                className={`w-full max-w-xl lg:max-w-2xl object-contain relative z-10 transition-transform duration-700 hover:scale-110 hover:-rotate-1 ${monkeyInView ? 'animate-monkey' : 'opacity-0'}`}
                style={{
                  WebkitMaskImage: 'linear-gradient(to right, transparent 0%, black 15%), linear-gradient(to top, transparent 0%, black 15%)',
                  WebkitMaskComposite: 'source-in',
                  maskImage: 'linear-gradient(to right, transparent 0%, black 15%), linear-gradient(to top, transparent 0%, black 15%)',
                  maskComposite: 'intersect'
                }}
              />
            </div>

            {/* Right: Content */}
            <div className="flex flex-col gap-6">
              <h3 className="text-3xl lg:text-4xl font-bold text-white leading-tight">
                Your Proactive Therapy Companion
              </h3>
              <p className="text-lg text-slate-400 leading-relaxed">
                Nexi isn't just a chatbot. It is an advanced multimodal AI designed to understand you on a deeper level. By analyzing your voice nuances, facial expressions, and text in real-time, Nexi provides empathetic, personalized mental wellness support.
              </p>

              <div className="flex flex-col gap-4 mt-4">
                <div className="flex items-start gap-4">
                  <div className="p-2 rounded-xl bg-blue-500/20 text-blue-400 shrink-0">
                    <Activity size={24} />
                  </div>
                  <div>
                    <h4 className="font-bold text-slate-200">Real-time Empathy</h4>
                    <p className="text-sm text-slate-400 mt-1">Adapts its responses dynamically based on your live emotional state.</p>
                  </div>
                </div>

                <div className="flex items-start gap-4 mt-2">
                  <div className="p-2 rounded-xl bg-purple-500/20 text-purple-400 shrink-0">
                    <Shield size={24} />
                  </div>
                  <div>
                    <h4 className="font-bold text-slate-200">Safe & Confidential</h4>
                    <p className="text-sm text-slate-400 mt-1">100% private interactions, acting as a secure space for your thoughts.</p>
                  </div>
                </div>
              </div>

              <div className="mt-8">
                <Link
                  to={isLoggedIn ? "/therapy" : "/login"}
                  className="inline-flex items-center gap-2 px-8 py-4 bg-white/10 hover:bg-white/20 border border-white/20 rounded-full transition-all text-white font-semibold hover:scale-105"
                >
                  Talk to Nexi <ArrowRight size={18} />
                </Link>
              </div>
            </div>
          </div>
        </section>

        {/* 5. PRIVACY & TRUST */}
        <section id="privacy" className="relative z-10 px-4 py-20 max-w-4xl mx-auto w-full text-center scroll-mt-24">
          <div className="relative rounded-3xl p-8 md:p-12 bg-gradient-to-b from-emerald-950/20 via-slate-900/50 to-slate-950/70 border border-emerald-500/15 backdrop-blur-sm shadow-[0_4px_30px_rgba(0,0,0,0.2)]">
            <Shield className="w-14 h-14 md:w-16 md:h-16 text-emerald-400 mx-auto mb-6 drop-shadow-[0_0_20px_rgba(16,185,129,0.35)]" />
            <h2 className="text-3xl md:text-5xl font-bold tracking-tight text-white mb-3">
              Privacy &amp; Trust
            </h2>
            <p className="text-base md:text-lg font-medium text-emerald-300/90 mb-4 tracking-wide">
              Privacy-conscious data handling, built into PsyNexus.
            </p>
            <p className="text-slate-300 text-sm md:text-base leading-relaxed max-w-xl mx-auto mb-8 font-light">
              Your trust comes first. Audio and facial uploads are processed transiently and deleted immediately after analysis—never permanently stored. Your conversations and wellness records remain strictly private, secure, and accessible only to you.
            </p>
            <div className="flex flex-wrap items-center justify-center gap-3 sm:gap-4 text-xs md:text-sm text-slate-300">
              <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-emerald-500/10 border border-emerald-500/20 text-emerald-200/90">
                <FileCheck className="w-4 h-4 text-emerald-400" />
                <span>Temporary Media Cleanup</span>
              </div>
              <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-emerald-500/10 border border-emerald-500/20 text-emerald-200/90">
                <LockKeyhole className="w-4 h-4 text-emerald-400" />
                <span>Authenticated Access</span>
              </div>
            </div>
          </div>
        </section>

        {/* 6. FOOTER */}
        <footer className="relative z-10 w-full border-t border-white/10 py-8 px-6 mt-12 bg-slate-950/40 backdrop-blur-sm">
          <div className="max-w-5xl mx-auto flex flex-col items-center justify-center gap-2">
            {/* Brand Info */}
            <h2 className="text-2xl font-bold text-white font-display tracking-tight">PsyNexus</h2>
            <p className="text-sm text-slate-400">One Mind. Multiple Signals.</p>
          </div>

          {/* Copyright & Disclaimer */}
          <div className="max-w-5xl mx-auto mt-6 pt-6 border-t border-white/5 flex flex-col md:flex-row justify-between items-center gap-4 text-xs text-slate-500">
            <div>&copy; {new Date().getFullYear()} PsyNexus. All rights reserved.</div>
            <div className="text-slate-500 text-center md:text-right">
              For wellness &amp; exploratory tracking. Not intended for clinical diagnosis.
            </div>
          </div>
        </footer>
      </div>
    </div>
  );
}
