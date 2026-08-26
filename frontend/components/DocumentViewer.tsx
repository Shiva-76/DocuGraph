"use client";

import { motion } from 'framer-motion';

interface DocumentViewerProps {
  imagePath: string | null;
  hoveredBox: number[] | null;
}

export default function DocumentViewer({ imagePath, hoveredBox }: DocumentViewerProps) {
  // hoveredBox is [ymin, xmin, ymax, xmax] normalized between 0-1000
  // we need to map to percentage for top, left, width, height
  
  let boxStyle = {};
  if (hoveredBox && hoveredBox.length === 4) {
    const [ymin, xmin, ymax, xmax] = hoveredBox;
    boxStyle = {
      top: `${(ymin / 1000) * 100}%`,
      left: `${(xmin / 1000) * 100}%`,
      height: `${((ymax - ymin) / 1000) * 100}%`,
      width: `${((xmax - xmin) / 1000) * 100}%`,
    };
  }

  return (
    <div className="flex flex-col h-full glass-panel rounded-2xl overflow-hidden border-white/10">
      <div className="p-4 border-b border-white/10 bg-white/5 backdrop-blur-md z-10 flex justify-between items-center">
        <h2 className="text-lg font-bold text-white/90">Document View</h2>
        {imagePath && <span className="text-xs px-2 py-1 bg-blue-500/20 text-blue-300 rounded-full border border-blue-500/30">Active</span>}
      </div>

      <div className="flex-1 overflow-auto p-4 flex items-center justify-center bg-black/40 relative">
        {!imagePath ? (
          <div className="text-white/40 text-sm flex flex-col items-center">
            <div className="w-24 h-32 border-2 border-dashed border-white/20 rounded-lg flex items-center justify-center mb-4">
              <span className="text-2xl opacity-20">📄</span>
            </div>
            Waiting for retrieval...
          </div>
        ) : (
          <div className="relative shadow-2xl bg-white">
            <img 
              src={`http://localhost:8000/${imagePath}`} 
              alt="Retrieved Document" 
              className="max-w-full h-auto object-contain"
            />
            {/* SVG overlay for glowing box */}
            {hoveredBox && (
              <motion.div
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                className="absolute border-2 border-red-500 glow-box bg-red-500/10 pointer-events-none rounded-sm transition-all duration-200"
                style={boxStyle}
              />
            )}
          </div>
        )}
      </div>
    </div>
  );
}
