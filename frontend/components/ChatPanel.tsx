"use client";

import { useState, useRef, useEffect } from 'react';
import { Send, Loader2 } from 'lucide-react';
import { motion } from 'framer-motion';

interface ChatPanelProps {
  onRetrievalComplete: (data: any) => void;
  onHoverBox: (box: number[] | null) => void;
}

export default function ChatPanel({ onRetrievalComplete, onHoverBox }: ChatPanelProps) {
  const [query, setQuery] = useState('');
  const [messages, setMessages] = useState<{role: 'user'|'assistant', text: string}[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim()) return;

    const userQuery = query;
    setQuery('');
    setMessages(prev => [...prev, { role: 'user', text: userQuery }]);
    setIsLoading(true);

    try {
      // Step 1: Hybrid Retrieval
      const retRes = await fetch('http://localhost:8000/api/retrieve', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: userQuery })
      });
      
      if (!retRes.ok) throw new Error('Retrieval failed');
      const retData = await retRes.json();
      onRetrievalComplete(retData);

      // Step 2: SSE Synthesis
      setMessages(prev => [...prev, { role: 'assistant', text: '' }]);
      
      const synthRes = await fetch('http://localhost:8000/api/synthesize', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: userQuery, context: retData })
      });

      if (!synthRes.body) throw new Error('No readable stream');
      const reader = synthRes.body.getReader();
      const decoder = new TextDecoder();
      let done = false;
      let buffer = '';

      while (!done) {
        const { value, done: doneReading } = await reader.read();
        done = doneReading;
        buffer += decoder.decode(value, { stream: true });

        const parts = buffer.split('\n\n');
        buffer = parts.pop() || ''; // Keep the incomplete chunk in the buffer

        for (const part of parts) {
          if (part.startsWith('data: ')) {
            const dataStr = part.replace('data: ', '');
            if (dataStr === '[DONE]') {
              done = true;
              break;
            }
            try {
              const data = JSON.parse(dataStr);
              if (data.text) {
                setMessages(prev => {
                  const newMsgs = [...prev];
                  newMsgs[newMsgs.length - 1].text += data.text;
                  return newMsgs;
                });
              }
            } catch (err) {
              console.error('Error parsing SSE json', err);
            }
          }
        }
      }
    } catch (err) {
      console.error(err);
      setMessages(prev => [...prev, { role: 'assistant', text: 'An error occurred during synthesis.' }]);
    } finally {
      setIsLoading(false);
    }
  };

  // Function to wrap bounding boxes in interactive spans
  const renderMessageWithBoxes = (text: string) => {
    // Regex to match [ymin, xmin, ymax, xmax]
    const boxRegex = /(\[\s*\d+\s*,\s*\d+\s*,\s*\d+\s*,\s*\d+\s*\])/g;
    const parts = text.split(boxRegex);
    
    return parts.map((part, idx) => {
      if (part.match(boxRegex)) {
        try {
          const coords = JSON.parse(part) as number[];
          return (
            <span 
              key={idx}
              className="px-1 py-0.5 mx-1 rounded bg-red-500/20 border border-red-500/50 cursor-pointer hover:bg-red-500/40 transition-colors text-red-300 font-mono text-xs"
              onMouseEnter={() => onHoverBox(coords)}
              onMouseLeave={() => onHoverBox(null)}
            >
              citation
            </span>
          );
        } catch {
          return part;
        }
      }
      return <span key={idx}>{part}</span>;
    });
  };

  return (
    <div className="flex flex-col h-full glass-panel rounded-2xl overflow-hidden border-white/10 relative">
      {/* Header */}
      <div className="p-4 border-b border-white/10 bg-white/5 backdrop-blur-md z-10">
        <h2 className="text-xl font-bold glow-text bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-purple-500">
          DocuGraph AI
        </h2>
        <p className="text-xs text-white/50">Multimodal GraphRAG</p>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.length === 0 && (
          <div className="h-full flex flex-col items-center justify-center text-center opacity-50 space-y-4">
            <div className="w-16 h-16 rounded-full bg-gradient-to-tr from-blue-500 to-purple-500 blur-xl absolute" />
            <p className="relative z-10 text-sm">Ask questions about your documents.<br/>Hover over citations to see bounding boxes.</p>
          </div>
        )}
        {messages.map((msg, i) => (
          <motion.div 
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            key={i} 
            className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div className={`max-w-[85%] rounded-2xl p-3 text-sm leading-relaxed shadow-lg ${
              msg.role === 'user' 
                ? 'bg-blue-600/30 border border-blue-500/30 text-blue-50' 
                : 'bg-white/5 border border-white/10 text-white/90'
            }`}>
              {msg.role === 'assistant' ? renderMessageWithBoxes(msg.text) : msg.text}
            </div>
          </motion.div>
        ))}
        {isLoading && messages[messages.length - 1]?.role !== 'assistant' && (
          <div className="flex justify-start">
            <div className="bg-white/5 border border-white/10 rounded-2xl p-3">
              <Loader2 className="w-4 h-4 animate-spin text-purple-400" />
            </div>
          </div>
        )}
        <div ref={endRef} />
      </div>

      {/* Input */}
      <div className="p-4 border-t border-white/10 bg-black/20">
        <form onSubmit={handleSubmit} className="relative flex items-center">
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            disabled={isLoading}
            placeholder="Ask about financial figures, clauses..."
            className="w-full bg-white/5 border border-white/10 rounded-full py-3 px-5 pr-12 focus:outline-none focus:ring-2 focus:ring-purple-500/50 text-sm text-white placeholder-white/40 transition-all disabled:opacity-50"
          />
          <button 
            type="submit"
            disabled={isLoading || !query.trim()}
            className="absolute right-2 p-2 rounded-full bg-gradient-to-r from-blue-500 to-purple-600 hover:opacity-80 transition-opacity disabled:opacity-50"
          >
            <Send className="w-4 h-4 text-white" />
          </button>
        </form>
      </div>
    </div>
  );
}
