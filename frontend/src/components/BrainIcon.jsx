import React from 'react';
import { Brain } from 'lucide-react';

export default function BrainIcon({ className = "w-12 h-12" }) {
  // 13 internal nodes mapped on a 24x24 grid (matching Lucide Brain icon bounds)
  // This perfectly places the neuron nodes inside the two hemispheres of the actual brain shape.
  const nodes = [
    // Left hemisphere
    { id: 0, cx: 7, cy: 7, r: 0.8, fill: "#60a5fa", pulse: true, dur: "2s" },
    { id: 1, cx: 4, cy: 12, r: 0.5, fill: "#3b82f6" },
    { id: 2, cx: 6.5, cy: 16.5, r: 0.7, fill: "#8b5cf6", pulse: true, dur: "3s" },
    { id: 3, cx: 9.5, cy: 9, r: 0.6, fill: "#a855f7" },
    { id: 4, cx: 9, cy: 17, r: 0.5, fill: "#6366f1" },
    
    // Right hemisphere
    { id: 5, cx: 17, cy: 7, r: 0.8, fill: "#818cf8", pulse: true, dur: "2.5s" },
    { id: 6, cx: 20, cy: 12, r: 0.5, fill: "#a855f7" },
    { id: 7, cx: 17.5, cy: 16.5, r: 0.7, fill: "#8b5cf6", pulse: true, dur: "4s" },
    { id: 8, cx: 14.5, cy: 9, r: 0.6, fill: "#a855f7" },
    { id: 9, cx: 15, cy: 17, r: 0.5, fill: "#3b82f6" },
    
    // Core / Midline
    { id: 10, cx: 12, cy: 13, r: 1, fill: "#c7d2fe", pulse: true, dur: "2s" },
    { id: 11, cx: 12, cy: 6, r: 0.7, fill: "#93c5fd" },
    { id: 12, cx: 12, cy: 18.5, r: 0.8, fill: "#d8b4fe", pulse: true, dur: "3.5s" }
  ];

  const edges = [
    // Left side connections
    [0, 1], [1, 2], [2, 4], [0, 3], [1, 3], [2, 10], [4, 10], [3, 10], [4, 12],
    // Right side connections
    [5, 6], [6, 7], [7, 9], [5, 8], [6, 8], [7, 10], [9, 10], [8, 10], [9, 12],
    // Core connections
    [0, 11], [5, 11], [3, 11], [8, 11], [11, 10], [10, 12]
  ];

  return (
    <div className={`relative ${className}`}>
      {/* Background True Brain Shape */}
      <Brain className="absolute inset-0 w-full h-full text-indigo-500/40" strokeWidth={1.2} />
      
      {/* Overlay Neural Network */}
      <svg 
        viewBox="0 0 24 24" 
        className="absolute inset-0 w-full h-full z-10"
        xmlns="http://www.w3.org/2000/svg"
      >
        <defs>
          <filter id="glowEffectBrain" x="-50%" y="-50%" width="200%" height="200%">
            <feGaussianBlur stdDeviation="0.4" result="blur" />
            <feComposite in="SourceGraphic" in2="blur" operator="over" />
          </filter>
        </defs>

        {/* Edges */}
        <g stroke="#6366f1" strokeWidth="0.2" strokeOpacity="0.6" strokeLinecap="round">
          {edges.map(([start, end], index) => {
            const n1 = nodes[start];
            const n2 = nodes[end];
            return (
              <line 
                key={`edge-${index}`} 
                x1={n1.cx} y1={n1.cy} 
                x2={n2.cx} y2={n2.cy} 
              />
            );
          })}
        </g>

        {/* Animated Data Streams */}
        <g fill="none" strokeWidth="0.4" strokeLinecap="round" filter="url(#glowEffectBrain)">
          <path 
            d={`M ${nodes[1].cx} ${nodes[1].cy} L ${nodes[3].cx} ${nodes[3].cy} L ${nodes[10].cx} ${nodes[10].cy} L ${nodes[12].cx} ${nodes[12].cy}`} 
            stroke="#60a5fa" strokeDasharray="3 20" className="animate-data-stream" 
          />
          <path 
            d={`M ${nodes[6].cx} ${nodes[6].cy} L ${nodes[8].cx} ${nodes[8].cy} L ${nodes[10].cx} ${nodes[10].cy} L ${nodes[11].cx} ${nodes[11].cy}`} 
            stroke="#a855f7" strokeDasharray="4 25" className="animate-data-stream" style={{ animationDelay: '0.5s' }} 
          />
          <path 
            d={`M ${nodes[0].cx} ${nodes[0].cy} L ${nodes[11].cx} ${nodes[11].cy} L ${nodes[5].cx} ${nodes[5].cy} L ${nodes[8].cx} ${nodes[8].cy} L ${nodes[10].cx} ${nodes[10].cy}`} 
            stroke="#34d399" strokeDasharray="2 15" className="animate-data-stream-fast" style={{ animationDelay: '0.2s' }} 
          />
        </g>

        {/* Nodes */}
        <g>
          {nodes.map((node) => (
            <g key={`node-${node.id}`}>
              {node.pulse && (
                <circle 
                  cx={node.cx} cy={node.cy} r={node.r * 1.5} 
                  fill={node.fill} className="animate-pulse opacity-40" 
                  style={{ animationDuration: node.dur }} 
                />
              )}
              <circle 
                cx={node.cx} cy={node.cy} r={node.r} 
                fill={node.pulse ? '#fff' : node.fill} 
                filter={node.pulse ? "url(#glowEffectBrain)" : undefined}
              />
            </g>
          ))}
        </g>
      </svg>
    </div>
  );
}
