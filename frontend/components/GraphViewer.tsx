"use client";

import dynamic from 'next/dynamic';
import { useEffect, useState, useRef } from 'react';

// Force Graph must be imported dynamically with ssr disabled
const ForceGraph2D = dynamic(() => import('react-force-graph-2d'), { ssr: false });

interface GraphViewerProps {
  graphData: any;
}

export default function GraphViewer({ graphData }: GraphViewerProps) {
  const [data, setData] = useState({ nodes: [], links: [] });
  const [dimensions, setDimensions] = useState({ width: 0, height: 0 });
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!graphData || !graphData.entities) return;

    const nodes = graphData.entities.map((ent: any) => ({
      id: ent.id,
      name: ent.id, // Using id as name for simplicity, or description if short
      val: 2, // Size
      group: ent.type,
      color: ent.type === 'Document' ? '#3b82f6' : '#a855f7' // Blue vs Purple
    }));

    const links = graphData.relationships.map((rel: any) => ({
      source: rel.source_id,
      target: rel.target_id,
      name: rel.type
    }));

    setData({ nodes, links });
  }, [graphData]);

  useEffect(() => {
    // Update dimensions for the canvas
    if (containerRef.current) {
      setDimensions({
        width: containerRef.current.clientWidth,
        height: containerRef.current.clientHeight
      });
    }
  }, [containerRef, data]);

  return (
    <div className="flex flex-col h-full glass-panel rounded-2xl overflow-hidden border-white/10" ref={containerRef}>
      <div className="p-4 border-b border-white/10 bg-white/5 backdrop-blur-md z-10 flex justify-between items-center">
        <h2 className="text-lg font-bold text-white/90">Knowledge Graph</h2>
        <span className="text-xs px-2 py-1 bg-purple-500/20 text-purple-300 rounded-full border border-purple-500/30">
          {data.nodes.length} Nodes
        </span>
      </div>

      <div className="flex-1 overflow-hidden relative bg-black/60">
        {data.nodes.length === 0 ? (
          <div className="absolute inset-0 flex items-center justify-center text-white/40 text-sm">
            No graph data available
          </div>
        ) : (
          <ForceGraph2D
            width={dimensions.width || 400}
            height={dimensions.height || 600}
            graphData={data}
            nodeLabel="name"
            nodeColor="color"
            nodeRelSize={6}
            linkColor={() => 'rgba(255,255,255,0.2)'}
            linkWidth={1.5}
            linkDirectionalParticles={2}
            linkDirectionalParticleSpeed={0.005}
            backgroundColor="transparent"
          />
        )}
      </div>
    </div>
  );
}
