
import React from 'react';
import { REPUTABLE_SOURCES } from '../services/geminiService';

interface SourcesDrawerProps {
  isOpen: boolean;
  onClose: () => void;
}

const SourcesDrawer: React.FC<SourcesDrawerProps> = ({ isOpen, onClose }) => {
  return (
    <>
      {/* Overlay */}
      <div 
        className={`fixed inset-0 bg-slate-950/80 backdrop-blur-md z-[110] transition-opacity duration-500 ${
          isOpen ? 'opacity-100' : 'opacity-0 pointer-events-none'
        }`}
        onClick={onClose}
      />
      
      {/* Drawer */}
      <div 
        className={`fixed top-0 right-0 h-full w-full max-w-sm bg-slate-900 border-l border-slate-800 shadow-[0_0_100px_rgba(0,0,0,0.8)] z-[120] transform transition-transform duration-500 ease-in-out ${
          isOpen ? 'translate-x-0' : 'translate-x-full'
        }`}
      >
        <div className="flex flex-col h-full">
          <div className="p-8 border-b border-slate-800 flex flex-col bg-slate-950 relative">
            <div className="absolute top-0 left-0 bottom-0 w-1 bg-red-600"></div>
            <div className="flex items-center justify-between mb-2">
              <h2 className="text-xl font-black text-white uppercase tracking-tighter serif italic">
                INTELLIGENCE NETWORK
              </h2>
              <button 
                onClick={onClose}
                className="p-1 hover:text-red-500 transition-colors text-slate-500"
              >
                <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M6 18L18 6M6 6l18 18" />
                </svg>
              </button>
            </div>
            <p className="text-[10px] text-slate-500 font-black uppercase tracking-[0.3em]">Authorized Information Nodes</p>
          </div>
          
          <div className="flex-1 overflow-y-auto p-8 custom-scrollbar space-y-10">
            <div className="bg-slate-950/50 p-5 border border-slate-800">
              <p className="text-xs text-slate-400 leading-loose font-medium italic">
                "Veritas Intelligence aggregates high-fidelity reporting from vetted journalistic organizations globally. Every data point is subject to algorithmic fact-grounding."
              </p>
            </div>

            <div className="space-y-4">
              <h3 className="text-[10px] font-black text-slate-600 uppercase tracking-[0.4em] mb-6">AUTHORIZED REPOSITORIES</h3>
              <div className="space-y-0 border-t border-slate-800">
                {REPUTABLE_SOURCES.map((source, index) => (
                  <div key={index} className="py-4 border-b border-slate-800 flex items-center group cursor-default">
                    <div className="w-10 h-10 border border-slate-800 flex items-center justify-center mr-5 group-hover:border-red-700 transition-colors bg-slate-950">
                      <span className="text-[10px] font-black text-slate-600 group-hover:text-red-600 italic">
                        {String(index + 1).padStart(2, '0')}
                      </span>
                    </div>
                    <span className="text-xs font-black text-slate-400 uppercase tracking-widest group-hover:text-white transition-colors">
                      {source}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          </div>

          <div className="p-8 border-t border-slate-800 bg-slate-950">
            <div className="flex items-center space-x-2">
               <span className="w-1.5 h-1.5 bg-red-600 rounded-full"></span>
               <p className="text-[9px] text-slate-500 font-black uppercase tracking-[0.2em]">
                 Data integrity verified at source
               </p>
            </div>
          </div>
        </div>
      </div>
    </>
  );
};

export default SourcesDrawer;
