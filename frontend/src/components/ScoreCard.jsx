import React from 'react';

export default function ScoreCard({ score, riskLevel }) {
  // Determine dynamic styling based on the risk level
  let colorClass = 'text-emerald-400 border-emerald-500/50 bg-emerald-500/10 shadow-emerald-500/20';
  if (riskLevel === 'Moderate') {
    colorClass = 'text-orange-400 border-orange-500/50 bg-orange-500/10 shadow-orange-500/20';
  } else if (riskLevel === 'High') {
    colorClass = 'text-red-400 border-red-500/50 bg-red-500/10 shadow-red-500/20';
  }

  return (
    <div className={`inline-flex flex-col items-center justify-center w-56 h-56 rounded-full border-8 shadow-2xl transition-all duration-300 hover:scale-105 hover:-translate-y-1 ${colorClass}`}>
      <span className="text-7xl font-bold text-white tracking-tighter">{score}</span>
      <span className={`text-lg font-bold tracking-widest uppercase mt-2 ${colorClass.split(' ')[0]}`}>
        {riskLevel}
      </span>
    </div>
  );
}
