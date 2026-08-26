"use client";

import { useState } from "react";
import ChatPanel from "@/components/ChatPanel";
import DocumentViewer from "@/components/DocumentViewer";
import GraphViewer from "@/components/GraphViewer";

export default function Home() {
  const [retrievalData, setRetrievalData] = useState<any>(null);
  const [hoveredBox, setHoveredBox] = useState<number[] | null>(null);

  // Derive the active image from retrievalData pages (use first page)
  const activeImage = retrievalData?.pages?.length > 0 ? retrievalData.pages[0].image_path : null;
  const graphData = retrievalData?.graph || null;

  return (
    <main className="h-screen w-screen p-4 flex gap-4">
      {/* Left Pane: Chat & Streaming */}
      <div className="w-[30%] h-full">
        <ChatPanel 
          onRetrievalComplete={setRetrievalData} 
          onHoverBox={setHoveredBox} 
        />
      </div>

      {/* Center Pane: Document Viewer */}
      <div className="w-[40%] h-full">
        <DocumentViewer 
          imagePath={activeImage} 
          hoveredBox={hoveredBox} 
        />
      </div>

      {/* Right Pane: Graph Viewer */}
      <div className="w-[30%] h-full">
        <GraphViewer graphData={graphData} />
      </div>
    </main>
  );
}
