
import React, { useState, useEffect, useCallback, useMemo } from 'react';
import Header from './components/Header';
import NewsCard from './components/NewsCard';
import VerificationPanel from './components/VerificationPanel';
import SourcesDrawer from './components/SourcesDrawer';
import { GeminiService } from './services/geminiService';
import { NewsHeadline, VerificationReport, AppStatus } from './types';

const App: React.FC = () => {
  const [headlines, setHeadlines] = useState<NewsHeadline[]>([]);
  const [activeReport, setActiveReport] = useState<VerificationReport | null>(null);
  const [status, setStatus] = useState<AppStatus>(AppStatus.IDLE);
  const [selectedHeadlineTitle, setSelectedHeadlineTitle] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedCategory, setSelectedCategory] = useState<string>('all');
  const [topicQuery, setTopicQuery] = useState('');
  const [activeTopic, setActiveTopic] = useState<string | null>(null);
  const [isDrawerOpen, setIsDrawerOpen] = useState(false);
  const [lastSyncTime, setLastSyncTime] = useState<Date | null>(null);

  const gemini = useMemo(() => new GeminiService(), []);

  const loadHeadlines = useCallback(async (topic?: string) => {
    setStatus(AppStatus.FETCHING_HEADLINES);
    setError(null);
    try {
      const data = await gemini.fetchTopHeadlines(topic);
      setHeadlines(data);
      setActiveTopic(topic || null);
      setSelectedCategory('all'); 
      setLastSyncTime(new Date());
      setStatus(AppStatus.IDLE);
    } catch (err) {
      console.error(err);
      setError("FAILED TO ESTABLISH CONNECTION WITH DATA REPOSITORIES.");
      setStatus(AppStatus.ERROR);
    }
  }, [gemini]);

  // Automatic Sync Effect: Trigger every 30 minutes from the last successful sync
  useEffect(() => {
    if (!lastSyncTime) return;

    const intervalId = setTimeout(() => {
      console.log("Automatic 30-minute sync triggered...");
      loadHeadlines(activeTopic || undefined);
    }, 30 * 60 * 1000); // 30 minutes

    return () => clearTimeout(intervalId);
  }, [lastSyncTime, activeTopic, loadHeadlines]);

  const handleTopicScan = (e: React.FormEvent) => {
    e.preventDefault();
    if (topicQuery.trim()) {
      loadHeadlines(topicQuery);
    }
  };

  const clearTopicScan = () => {
    setTopicQuery('');
    loadHeadlines();
  };

  const verifyNews = async (headline: string) => {
    setSelectedHeadlineTitle(headline);
    setStatus(AppStatus.VERIFYING);
    setError(null);
    try {
      const report = await gemini.verifyHeadline(headline);
      setActiveReport(report);
      setStatus(AppStatus.IDLE);
    } catch (err) {
      console.error(err);
      setError("INTELLIGENCE SYNTHESIS FAILED.");
      setStatus(AppStatus.ERROR);
    }
  };

  const categories = useMemo(() => {
    const unique = Array.from(new Set(headlines.map(h => h.category)));
    return ['all', ...unique.sort()];
  }, [headlines]);

  const filteredHeadlines = useMemo(() => {
    let result = headlines;
    if (selectedCategory !== 'all') {
      result = result.filter(h => h.category === selectedCategory);
    }
    if (searchQuery.trim()) {
      const query = searchQuery.toLowerCase();
      result = result.filter(h => 
        h.title.toLowerCase().includes(query) || 
        h.source.toLowerCase().includes(query) || 
        h.summary.toLowerCase().includes(query) ||
        h.category.toLowerCase().includes(query)
      );
    }
    return result;
  }, [headlines, searchQuery, selectedCategory]);

  useEffect(() => {
    loadHeadlines();
  }, [loadHeadlines]);

  const formatTime = (date: Date | null) => {
    if (!date) return "--:--:--";
    return date.toLocaleTimeString('it-IT', { hour12: false });
  };

  // Duplicate the headlines for a seamless ticker loop
  const tickerContent = useMemo(() => {
    if (headlines.length === 0) return null;
    
    const items = headlines.map(h => (
      <span key={h.id} className="mx-16 inline-flex items-center shrink-0">
        <span className="text-red-200 opacity-40 mr-4 font-mono">//</span>
        <span className="text-sm font-black">{h.title}</span>
        <span className="ml-4 text-red-100/40 px-2 py-0.5 border border-red-400/20 rounded-sm text-[10px] tracking-widest font-mono">
          {h.source}
        </span>
      </span>
    ));

    return (
      <>
        <span className="bg-white text-red-700 px-4 py-1.5 font-black mx-10 rounded-sm shadow-lg scale-110 shrink-0">
          MAIN NEWS
        </span>
        {items}
        {/* Repeat exactly once for seamless looping */}
        <span className="bg-white text-red-700 px-4 py-1.5 font-black mx-10 rounded-sm shadow-lg scale-110 shrink-0">
          MAIN NEWS
        </span>
        {items}
      </>
    );
  }, [headlines]);

  return (
    <div className="min-h-screen bg-slate-950 text-slate-200 flex flex-col">
      <Header />
      
      <main className="flex-1 max-w-7xl mx-auto w-full px-4 sm:px-6 lg:px-8 py-10 pb-32">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-10 h-full">
          
          {/* Left Column: Headlines & Scan */}
          <div className="lg:col-span-4 space-y-8 flex flex-col h-[calc(100vh-260px)]">
            
            {/* Topic Scan Section */}
            <div className="bg-slate-900 border-2 border-slate-800 p-6 relative">
              <div className="absolute top-0 left-0 h-1 w-12 bg-red-600"></div>
              <label className="block text-[10px] font-black text-slate-500 uppercase tracking-[0.4em] mb-4">
                Deep Global Intelligence Scan
              </label>
              <form onSubmit={handleTopicScan} className="flex gap-2">
                <input
                  type="text"
                  placeholder="SUBJECT (e.g., ENERGY CRISIS, AI POLICY)"
                  className="flex-1 bg-slate-950 border border-slate-800 px-4 py-3 text-xs text-white font-bold placeholder-slate-600 focus:outline-none focus:border-red-600 transition-all uppercase tracking-widest"
                  value={topicQuery}
                  onChange={(e) => setTopicQuery(e.target.value)}
                />
                <button 
                  type="submit"
                  disabled={status === AppStatus.FETCHING_HEADLINES || !topicQuery.trim()}
                  className="bg-red-700 hover:bg-red-600 disabled:bg-slate-800 text-white px-5 py-3 transition-all active:scale-95"
                >
                  <svg className={`h-5 w-5 ${status === AppStatus.FETCHING_HEADLINES ? 'animate-spin' : ''}`} fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M13 10V3L4 14h7v7l9-11h-7z" />
                  </svg>
                </button>
              </form>
              {activeTopic && (
                <div className="mt-4 flex items-center justify-between border-t border-slate-800 pt-3">
                  <span className="text-[10px] font-black text-red-500 uppercase tracking-widest truncate">
                    MODE: <span className="text-white italic">"{activeTopic}"</span>
                  </span>
                  <button onClick={clearTopicScan} className="text-[10px] font-black text-slate-500 hover:text-white uppercase tracking-tighter underline underline-offset-4">
                    RESET FEED
                  </button>
                </div>
              )}
            </div>

            <div className="flex flex-col space-y-3">
              <div className="flex items-center justify-between border-b border-slate-900 pb-2">
                <h2 className="text-sm font-black text-white uppercase tracking-[0.5em] flex items-center">
                  HEADLINES
                </h2>
                <div className="flex items-center space-x-4">
                  <button 
                    onClick={() => setIsDrawerOpen(true)}
                    className="text-[10px] font-black text-slate-500 hover:text-red-600 uppercase tracking-widest flex items-center transition-colors"
                  >
                    SOURCES
                  </button>
                  <button 
                    onClick={() => loadHeadlines(activeTopic || undefined)}
                    className="text-[10px] font-black text-red-600 hover:text-red-500 flex items-center transition-colors"
                    disabled={status === AppStatus.FETCHING_HEADLINES}
                  >
                    <svg className={`h-3 w-3 mr-1 ${status === AppStatus.FETCHING_HEADLINES ? 'animate-spin' : ''}`} fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                    </svg>
                    SYNC
                  </button>
                </div>
              </div>
              
              {/* Sync Status Label */}
              <div className="flex items-center justify-end space-x-2 px-1">
                <span className="text-[9px] font-black text-slate-600 uppercase tracking-widest">Last Intelligence Update:</span>
                <span className="text-[10px] font-mono font-bold text-blue-400 bg-slate-900/50 px-2 py-0.5 rounded border border-slate-800">
                  {formatTime(lastSyncTime)}
                </span>
                <div className="flex items-center space-x-1">
                   <div className="w-1.5 h-1.5 bg-green-500/50 rounded-full"></div>
                   <span className="text-[8px] font-bold text-slate-500 uppercase">30m Cycle</span>
                </div>
              </div>
            </div>

            <div className="space-y-4">
              <div className="grid grid-cols-2 gap-2">
                <div className="relative">
                  <select
                    value={selectedCategory}
                    onChange={(e) => setSelectedCategory(e.target.value)}
                    className="block w-full px-4 py-3 border border-slate-800 bg-slate-950 text-slate-200 text-[10px] font-black uppercase tracking-widest appearance-none focus:outline-none focus:border-red-600 transition-all"
                  >
                    {categories.map(cat => (
                      <option key={cat} value={cat}>
                        {cat === 'all' ? 'ALL CATEGORIES' : cat}
                      </option>
                    ))}
                  </select>
                  <div className="absolute inset-y-0 right-0 flex items-center pr-3 pointer-events-none text-slate-600">
                    <svg className="h-3 w-3" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M19 9l-7 7-7-7" />
                    </svg>
                  </div>
                </div>

                <div className="relative group">
                  <input
                    type="text"
                    placeholder="KEYWORD FILTER"
                    className="block w-full px-4 py-3 border border-slate-800 bg-slate-950 text-slate-200 text-[10px] font-black uppercase tracking-widest placeholder-slate-700 focus:outline-none focus:border-red-600 transition-all"
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                  />
                </div>
              </div>
            </div>

            <div className="flex-1 overflow-y-auto pr-2 custom-scrollbar space-y-0 pb-4 bg-slate-950 border border-slate-900">
              {status === AppStatus.FETCHING_HEADLINES && headlines.length === 0 ? (
                <div className="space-y-0">
                  {[1, 2, 3, 4, 5].map(i => (
                    <div key={i} className="p-5 border-b border-slate-900 animate-pulse">
                      <div className="h-2 w-16 bg-slate-900 rounded-sm mb-4"></div>
                      <div className="h-4 w-full bg-slate-900 rounded-sm mb-3"></div>
                      <div className="h-3 w-2/3 bg-slate-900 rounded-sm"></div>
                    </div>
                  ))}
                </div>
              ) : filteredHeadlines.length > 0 ? (
                filteredHeadlines.map(h => (
                  <NewsCard 
                    key={h.id} 
                    headline={h} 
                    onVerify={verifyNews} 
                    isActive={selectedHeadlineTitle === h.title}
                  />
                ))
              ) : (
                <div className="text-center py-20 px-4 border border-slate-900">
                  <h3 className="text-[10px] font-black text-slate-600 uppercase tracking-widest">No matching data points found</h3>
                </div>
              )}
            </div>
          </div>

          {/* Right Column: Verification Engine */}
          <div className="lg:col-span-8 h-[calc(100vh-260px)]">
            <VerificationPanel report={activeReport} isLoading={status === AppStatus.VERIFYING} />
          </div>
        </div>
      </main>

      {/* RADDOPPIATA BARRA DEL LIVE FEED (h-20) */}
      <div className="fixed bottom-0 left-0 right-0 h-20 bg-red-700 z-[100] border-t-2 border-red-800 flex items-center overflow-hidden shadow-[0_-8px_40px_rgba(185,28,28,0.3)]">
        <div className="bg-slate-950 h-full px-8 flex flex-col items-center justify-center z-10 border-r-2 border-red-800 shrink-0 shadow-2xl">
          <span className="text-[10px] font-black text-red-600 uppercase tracking-[0.5em] mb-1">INTEL</span>
          <span className="text-xs font-black text-white uppercase tracking-[0.2em]">LIVE FEED</span>
        </div>
        <div className="relative flex-1 overflow-hidden h-full flex items-center">
          <div className="animate-ticker text-white uppercase tracking-widest flex items-center">
            {headlines.length > 0 ? tickerContent : (
              <div className="flex items-center px-10">
                <span className="text-sm font-black opacity-50 italic">SYNCING GLOBAL NEWS REPOSITORIES ... STAND BY FOR SECURE DATA STREAM ...</span>
              </div>
            )}
          </div>
        </div>
      </div>

      <SourcesDrawer isOpen={isDrawerOpen} onClose={() => setIsDrawerOpen(false)} />
    </div>
  );
};

export default App;
