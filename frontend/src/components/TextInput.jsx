import React from 'react';

export default function TextInput({ value, onChange }) {
  const hasText = value && value.trim().length > 0;

  return (
    <div className="w-full max-w-xl mx-auto p-5 sm:p-6 bg-white/5 rounded-2xl border border-white/10 shadow-lg text-left flex flex-col justify-between">
      <textarea 
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder="How are you feeling today? Share your thoughts..."
        rows={6}
        className="w-full h-44 sm:h-52 glass-input resize-none text-sm sm:text-base p-4 rounded-xl leading-relaxed"
      ></textarea>
      <div className="flex items-center justify-between mt-3 px-1">
        <span className="text-xs text-slate-400">
          {value.length} {value.length === 1 ? 'char' : 'chars'}
        </span>
        {hasText && (
          <span className="text-xs sm:text-sm text-emerald-400 font-medium">
            ✓ Entry recorded
          </span>
        )}
      </div>
    </div>
  );
}
