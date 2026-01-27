
import React from 'react';
import { NewsHeadline } from '../types';

interface NewsCardProps {
  headline: NewsHeadline;
  onVerify: (headline: string) => void;
  isActive: boolean;
}

const NewsCard: React.FC<NewsCardProps> = ({ headline, onVerify, isActive }) => {
  return (
    <div 
      className={`group p-5 border-b-2 transition-all cursor-pointer relative ${
        isActive 
          ? 'bg-slate-900 border-red-600 shadow-xl z-10' 
          : 'bg-transparent border-slate-900 hover:bg-slate-900/50 hover:border-slate-800'
      }`}
      onClick={() => onVerify(headline.title)}
    >
      <div className="flex justify-between items-start mb-3">
        <div className="flex items-center gap-2">
          <span className="text-[9px] font-black text-red-500 uppercase tracking-widest border border-red-900/50 px-1.5 py-0.5 rounded-sm">
            {headline.category}
          </span>
          <span className="text-[10px] font-bold text-slate-500 italic">
            {headline.timestamp}
          </span>
        </div>
        {headline.isBreaking && (
          <span className="flex items-center text-[9px] font-black text-white bg-red-700 px-2 py-0.5 rounded-sm animate-pulse">
            URGENT
          </span>
        )}
      </div>
      
      <h3 className={`text-lg font-bold leading-tight mb-2 serif transition-colors ${
        isActive ? 'text-white' : 'text-slate-200 group-hover:text-white'
      }`}>
        {headline.title}
      </h3>
      
      <p className="text-xs text-slate-400 line-clamp-2 font-medium mb-4 leading-relaxed group-hover:text-slate-300">
        {headline.summary}
      </p>
      
      <div className="flex items-center justify-between">
        <span className="text-[11px] font-black text-slate-500 uppercase tracking-tighter">
          SOURCE: <span className="text-slate-300">{headline.source}</span>
        </span>
        <div className={`transition-opacity duration-300 ${isActive ? 'opacity-100' : 'opacity-0 group-hover:opacity-100'}`}>
          <div className="text-[10px] font-black text-red-500 uppercase flex items-center">
            Analyze Data
            <svg className="w-3 h-3 ml-1" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M13 7l5 5m0 0l-5 5m5-5H6" />
            </svg>
          </div>
        </div>
      </div>
      
      {isActive && (
        <div className="absolute left-0 top-0 bottom-0 w-1 bg-red-600"></div>
      )}
    </div>
  );
};

export default NewsCard;
