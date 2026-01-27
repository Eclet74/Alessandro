
import React, { useState, useEffect } from 'react';
import { VerificationReport } from '../types';
import { GeminiService } from '../services/geminiService';

interface VerificationPanelProps {
  report: VerificationReport | null;
  isLoading: boolean;
}

const VerificationPanel: React.FC<VerificationPanelProps> = ({ report, isLoading }) => {
  const [isTranslated, setIsTranslated] = useState(false);
  const [translatedHeadline, setTranslatedHeadline] = useState<string | null>(null);
  const [translatedSummary, setTranslatedSummary] = useState<string | null>(null);
  const [isTranslating, setIsTranslating] = useState(false);
  
  const gemini = new GeminiService();

  useEffect(() => {
    setIsTranslated(false);
    setTranslatedHeadline(null);
    setTranslatedSummary(null);
  }, [report]);

  const handleTranslate = async () => {
    if (!report || isTranslated) {
      setIsTranslated(!isTranslated);
      return;
    }

    setIsTranslating(true);
    try {
      const [tHeadline, tSummary] = await Promise.all([
        gemini.translateToItalian(report.headline, true),
        gemini.translateToItalian(report.objectiveSummary, false)
      ]);
      setTranslatedHeadline(tHeadline);
      setTranslatedSummary(tSummary);
      setIsTranslated(true);
    } catch (error) {
      console.error("Translation error:", error);
    } finally {
      setIsTranslating(false);
    }
  };

  if (isLoading) {
    return (
      <div className="bg-slate-900/50 rounded-lg border border-slate-800 p-12 h-full flex flex-col items-center justify-center space-y-6">
        <div className="relative">
          <div className="w-20 h-20 border-2 border-slate-800 border-t-red-600 rounded-full animate-spin"></div>
          <div className="absolute inset-0 flex items-center justify-center">
            <span className="text-[10px] font-black text-red-500 animate-pulse uppercase tracking-tighter">SECURE</span>
          </div>
        </div>
        <div className="text-center">
          <h3 className="text-xl font-black text-white uppercase tracking-tighter serif mb-2 italic">CROSS-REFERENCING DATASET</h3>
          <p className="text-xs text-slate-500 font-bold max-w-sm mx-auto uppercase tracking-widest leading-loose">
            Synthesizing intelligence from multiple high-fidelity global nodes...
          </p>
        </div>
      </div>
    );
  }

  if (!report) {
    return (
      <div className="bg-slate-900/20 rounded-lg border-2 border-dashed border-slate-800 p-12 h-full flex flex-col items-center justify-center text-center">
        <div className="w-24 h-24 border border-slate-800 rounded-sm flex items-center justify-center mb-6 bg-slate-900/40">
           <svg className="h-10 w-10 text-slate-700" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
           </svg>
        </div>
        <h3 className="text-2xl font-black text-slate-500 serif italic mb-3 uppercase tracking-tighter">Select Headline for Analysis</h3>
        <p className="text-xs text-slate-600 font-bold uppercase tracking-[0.2em] max-w-xs mx-auto">
          Veritas Intelligence utilizes deep search grounding to isolate verified facts.
        </p>
      </div>
    );
  }

  const currentHeadline = isTranslated ? (translatedHeadline || report.headline) : report.headline;
  const currentSummary = isTranslated ? (translatedSummary || report.objectiveSummary) : report.objectiveSummary;

  return (
    <div className="bg-slate-900 border-2 border-slate-800 h-full flex flex-col overflow-hidden shadow-2xl relative">
      <div className="absolute top-0 left-0 right-0 h-1 bg-red-600"></div>
      
      {/* 1. DOSSIER HEADER & RELIABILITY */}
      <div className="px-8 pt-8 pb-6 bg-slate-950 border-b border-slate-800 shrink-0">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-6 mb-6">
          <div className="flex items-center space-x-3">
            <div className="bg-red-700 text-white text-[10px] font-black px-2 py-1 rounded-sm uppercase tracking-widest">
              REPORT #{Math.floor(Math.random() * 90000 + 10000)}
            </div>
            <div className="h-4 w-px bg-slate-800"></div>
            <span className="text-[10px] font-black text-slate-500 uppercase tracking-[0.3em]">Confidential Brief</span>
          </div>

          <div className="flex items-center space-x-6">
             <button 
                onClick={handleTranslate}
                disabled={isTranslating}
                className={`text-[9px] font-black uppercase tracking-widest px-3 py-1.5 border rounded-sm transition-all ${
                  isTranslated 
                    ? 'bg-red-700 border-red-600 text-white' 
                    : 'bg-transparent border-slate-700 text-slate-400 hover:border-slate-500 hover:text-white'
                } ${isTranslating ? 'opacity-50 cursor-not-allowed' : ''}`}
              >
                {isTranslating ? 'Translating...' : (isTranslated ? 'Original View' : 'Translate to IT')}
             </button>
             
             <div className="flex flex-col items-end">
                <span className="text-[9px] font-black text-slate-500 uppercase tracking-widest mb-1">Reliability Score</span>
                <div className="flex items-center space-x-3">
                  <div className="w-24 h-1.5 bg-slate-800 rounded-full overflow-hidden">
                    <div 
                      className={`h-full transition-all duration-1000 ${report.reliabilityScore > 80 ? 'bg-green-500' : report.reliabilityScore > 50 ? 'bg-yellow-500' : 'bg-red-600'}`} 
                      style={{ width: `${report.reliabilityScore}%` }}
                    ></div>
                  </div>
                  <p className={`text-xl font-black serif italic leading-none ${report.reliabilityScore > 80 ? 'text-green-500' : report.reliabilityScore > 50 ? 'text-yellow-500' : 'text-red-500'}`}>
                    {report.reliabilityScore}%
                  </p>
                </div>
             </div>
          </div>
        </div>

        {/* 2. PRIMARY TITLE */}
        <div className="space-y-1">
          <span className="text-[10px] font-black text-red-600 uppercase tracking-widest">Subject Headline</span>
          <h2 className="text-2xl font-black serif text-white italic leading-tight">
            {currentHeadline}
          </h2>
          {isTranslated && (
            <div className="flex items-center space-x-2 mt-2">
              <span className="w-1.5 h-1.5 bg-blue-500 rounded-full animate-pulse"></span>
              <p className="text-[9px] font-bold text-blue-400 uppercase tracking-widest italic tracking-tighter">Italian Adaptation Active</p>
            </div>
          )}
        </div>
      </div>

      {/* 3. FACTUAL SYNTHESIS (MAIN BODY) */}
      <div className="flex-1 overflow-y-auto p-8 custom-scrollbar space-y-12 bg-slate-900/30">
        <section>
          <div className="flex items-center mb-6">
            <h3 className="text-[11px] font-black text-white uppercase tracking-[0.4em] bg-slate-800 px-3 py-1 mr-4 rounded-sm">Factual Synthesis</h3>
            <div className="flex-1 h-[1px] bg-slate-800/50"></div>
          </div>
          <div className={`text-slate-300 leading-relaxed font-medium text-base space-y-4`}>
            {currentSummary.split('\n').map((para, i) => para.trim() && (
              <p key={i} className="mb-4 text-justify hyphens-auto">
                {para}
              </p>
            ))}
          </div>
        </section>

        {/* 4. SOURCE REPOSITORY */}
        {report.sources.length > 0 && (
          <section>
            <div className="flex items-center mb-6">
              <h3 className="text-[11px] font-black text-white uppercase tracking-[0.4em] bg-slate-800 px-3 py-1 mr-4 rounded-sm">Verified Origins</h3>
              <div className="flex-1 h-[1px] bg-slate-800/50"></div>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {report.sources.map((source, idx) => (
                <a 
                  key={idx} 
                  href={source.uri} 
                  target="_blank" 
                  rel="noopener noreferrer"
                  className="group flex flex-col p-4 border border-slate-800 bg-slate-950/40 hover:bg-slate-800/40 hover:border-red-900/50 transition-all duration-300 rounded-sm"
                >
                  <div className="flex justify-between items-start mb-2">
                    <div className="flex items-center space-x-2">
                      <div className="w-1 h-3 bg-red-700"></div>
                      <span className="text-[10px] font-black text-slate-500 uppercase tracking-widest group-hover:text-red-500 transition-colors">
                        {new URL(source.uri).hostname.replace('www.', '')}
                      </span>
                    </div>
                    <svg className="h-3 w-3 text-slate-600 group-hover:text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" />
                    </svg>
                  </div>
                  <p className="text-sm font-bold text-slate-200 line-clamp-2 leading-snug group-hover:text-white font-sans">{source.title}</p>
                </a>
              ))}
            </div>
          </section>
        )}
      </div>

      {/* FOOTER ACTION BAR */}
      <div className="bg-slate-950 border-t border-slate-800 p-6 flex flex-col sm:flex-row justify-between items-center gap-4 shrink-0">
        <div className="flex items-center space-x-3 text-slate-500 font-bold uppercase text-[9px] tracking-widest">
          <span className="w-2 h-2 bg-red-600 rounded-full shadow-[0_0_8px_rgba(220,38,38,0.5)]"></span>
          <span>Verified Intelligence Data • Node 03-Flash</span>
        </div>
        <div className="flex space-x-3 w-full sm:w-auto">
          <button 
            onClick={() => window.print()}
            className="flex-1 sm:flex-none border border-slate-700 text-slate-300 text-[10px] font-black uppercase tracking-widest px-4 py-2 hover:bg-slate-800 transition-all rounded-sm"
          >
            Save PDF
          </button>
          <button 
            className="flex-1 sm:flex-none bg-white text-slate-950 text-[10px] font-black uppercase tracking-widest px-4 py-2 hover:bg-red-600 hover:text-white transition-all rounded-sm"
          >
            Export Brief
          </button>
        </div>
      </div>
    </div>
  );
};

export default VerificationPanel;
