
import React from 'react';

const Header: React.FC = () => {
  return (
    <header className="bg-slate-950 border-b-2 border-slate-800 sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-20">
          <div className="flex flex-col">
            <div className="flex items-center space-x-2">
              <span className="bg-red-700 text-white text-[10px] font-black px-1.5 py-0.5 tracking-tighter">GLOBAL</span>
              <h1 className="text-2xl font-black text-white tracking-tighter serif italic">
                VERITAS <span className="text-red-600 font-bold not-italic">INTELLIGENCE</span>
              </h1>
            </div>
            <p className="text-[10px] font-bold text-slate-500 tracking-[0.3em] uppercase ml-0.5">Automated Fact-Checking Engine</p>
          </div>
          
          <div className="hidden lg:flex items-center space-x-6">
            <div className="text-right">
              <p className="text-[10px] font-bold text-slate-400 uppercase tracking-widest">System Status</p>
              <div className="flex items-center justify-end space-x-2">
                <span className="w-1.5 h-1.5 bg-green-500 rounded-full animate-pulse"></span>
                <span className="text-xs font-black text-slate-200">ACTIVE SCANNING</span>
              </div>
            </div>
            <div className="h-8 w-px bg-slate-800"></div>
            <div className="text-right">
              <p className="text-[10px] font-bold text-slate-400 uppercase tracking-widest">Current Node</p>
              <p className="text-xs font-black text-slate-200">GEMINI-3-FLASH-P</p>
            </div>
          </div>
        </div>
      </div>
    </header>
  );
};

export default Header;
