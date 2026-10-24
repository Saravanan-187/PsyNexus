import React from 'react';

const FusionEngineIcon = ({ className = "w-20 h-20" }) => {
  return (
    <svg viewBox="0 0 100 100" className={className} xmlns="http://www.w3.org/2000/svg">
      <defs>
        {/* The main elliptical orbit path */}
        <path id="orbitPath" d="M 10,50 A 40,15 0 1,0 90,50 A 40,15 0 1,0 10,50" />
        
        {/* A tighter inner orbit path */}
        <path id="innerOrbitPath" d="M 25,50 A 25,8 0 1,0 75,50 A 25,8 0 1,0 25,50" />

        {/* Glow Filters */}
        <filter id="coreGlow" x="-50%" y="-50%" width="200%" height="200%">
          <feGaussianBlur stdDeviation="3" result="blur" />
          <feComposite in="SourceGraphic" in2="blur" operator="over" />
        </filter>
        <filter id="particleGlow" x="-50%" y="-50%" width="200%" height="200%">
          <feGaussianBlur stdDeviation="1.5" result="blur" />
          <feComposite in="SourceGraphic" in2="blur" operator="over" />
        </filter>
      </defs>

      {/* Background ambient glow */}
      <circle cx="50" cy="50" r="20" fill="currentColor" opacity="0.15" filter="url(#coreGlow)" />

      {/* Inner Core */}
      <circle cx="50" cy="50" r="10" fill="currentColor" opacity="0.95" filter="url(#coreGlow)" />

      {/* Ring 1 - Horizontal (Matches Voice - Blue) */}
      <g>
        <use href="#orbitPath" fill="none" stroke="#60a5fa" strokeWidth="1" opacity="0.4" strokeDasharray="4 4" />
        <circle r="3.5" fill="#60a5fa" filter="url(#particleGlow)">
          <animateMotion dur="4s" repeatCount="indefinite">
            <mpath href="#orbitPath" />
          </animateMotion>
        </circle>
        {/* Opposing smaller particle */}
        <circle r="2" fill="#60a5fa" filter="url(#particleGlow)">
          <animateMotion dur="4s" repeatCount="indefinite" keyPoints="1;0" keyTimes="0;1" calcMode="linear">
            <mpath href="#orbitPath" />
          </animateMotion>
        </circle>
      </g>

      {/* Ring 2 - Angled 60deg (Matches Text - Purple) */}
      <g transform="rotate(60 50 50)">
        <use href="#orbitPath" fill="none" stroke="#a855f7" strokeWidth="1" opacity="0.3" strokeDasharray="4 6" />
        <circle r="4" fill="#a855f7" filter="url(#particleGlow)">
          <animateMotion dur="5s" repeatCount="indefinite" begin="-1.5s">
            <mpath href="#orbitPath" />
          </animateMotion>
        </circle>
      </g>

      {/* Ring 3 - Angled -60deg (Matches Face - Emerald) */}
      <g transform="rotate(-60 50 50)">
        <use href="#orbitPath" fill="none" stroke="#34d399" strokeWidth="1" opacity="0.3" strokeDasharray="2 4" />
        <circle r="3" fill="#34d399" filter="url(#particleGlow)">
          <animateMotion dur="6s" repeatCount="indefinite" begin="-3s">
            <mpath href="#orbitPath" />
          </animateMotion>
        </circle>
      </g>
      
      {/* Inner fast ring (Core Processing) */}
      <g transform="rotate(30 50 50)">
        <use href="#innerOrbitPath" fill="none" stroke="currentColor" strokeWidth="0.5" opacity="0.4" />
        <circle r="2.5" fill="currentColor" filter="url(#particleGlow)">
          <animateMotion dur="2.5s" repeatCount="indefinite">
            <mpath href="#innerOrbitPath" />
          </animateMotion>
        </circle>
      </g>
    </svg>
  );
};

export default FusionEngineIcon;
