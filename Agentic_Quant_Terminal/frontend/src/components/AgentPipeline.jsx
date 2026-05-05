import { useState } from 'react';
import { Cpu, Database, ShieldAlert, Play, CheckCircle, XCircle, ArrowRight } from 'lucide-react';

export default function AgentPipeline() {
  const [newsText, setNewsText] = useState('Massive environmental violation and oil spill reported at major EM energy conglomerate, sparking protests.');
  const [vix, setVix] = useState(15.0);
  const [isLoading, setIsLoading] = useState(false);
  const [isScanning, setIsScanning] = useState(false);
  const [result, setResult] = useState(null);

  const handleScanLiveWeb = async () => {
    setIsScanning(true);
    setNewsText('📡 Scanning global news feeds for ESG controversies...');
    try {
      const response = await fetch('/api/v1/scan-live-news');
      const data = await response.json();
      setTimeout(() => {
        setNewsText(data.news_text);
        setIsScanning(false);
      }, 2000); // Artificial radar sweep delay
    } catch (error) {
      console.error("Error scanning live web:", error);
      setNewsText("Error: Failed to connect to live web feeds.");
      setIsScanning(false);
    }
  };

  const handleAnalyze = async () => {
    setIsLoading(true);
    setResult(null);
    try {
      const response = await fetch('/api/v1/analyze-news', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ news_text: newsText, current_vix: vix })
      });
      const data = await response.json();
      // Artificial delay to make the animation look cool
      setTimeout(() => {
        setResult(data);
        setIsLoading(false);
      }, 1500);
    } catch (error) {
      console.error("Error calling API:", error);
      setIsLoading(false);
    }
  };

  return (
    <div className="glass-panel-pro p-6 flex flex-col gap-6 h-full animate-slide-up">
      <div className="flex justify-between items-center border-b border-emerald-900/50 pb-4">
        <h2 className="text-xl font-bold flex items-center text-emerald-400">
          <Cpu className="mr-2" size={24} />
          Agentic Pipeline Console
        </h2>
        <div className="flex items-center gap-2 px-3 py-1 bg-slate-900/80 rounded-full border border-slate-700 text-xs text-slate-400">
          <span className={`w-2 h-2 rounded-full ${isLoading ? 'bg-emerald-500 animate-pulse' : 'bg-slate-600'}`}></span>
          {isLoading ? 'Processing Pipeline...' : 'System Idle'}
        </div>
      </div>

      {/* Inputs */}
      <div className="space-y-4">
        <div>
          <div className="flex justify-between items-center mb-2">
            <label className="block text-sm font-medium text-slate-400">Incoming Intelligence</label>
            <button 
              onClick={handleScanLiveWeb}
              disabled={isLoading || isScanning}
              className="flex items-center gap-1.5 px-3 py-1 bg-emerald-900/30 text-emerald-400 hover:bg-emerald-900/50 hover:text-emerald-300 border border-emerald-800/50 rounded-lg text-xs font-bold transition-colors disabled:opacity-50"
            >
              {isScanning ? <span className="animate-spin text-sm">📡</span> : <span className="text-sm">📡</span>}
              Auto-Scan Live Web
            </button>
          </div>
          <textarea
            value={newsText}
            onChange={(e) => setNewsText(e.target.value)}
            className={`w-full h-24 bg-slate-900/50 border rounded-xl p-3 text-slate-200 text-sm focus:border-emerald-500 focus:ring-1 focus:ring-emerald-500 transition-colors resize-none
              ${isScanning ? 'border-emerald-500/50 animate-pulse text-emerald-400 font-mono' : 'border-slate-700/50'}`}
            placeholder="Paste breaking news here..."
            disabled={isScanning}
          />
        </div>
        
        <div>
          <div className="flex justify-between text-sm mb-2">
            <label className="font-medium text-slate-400">Macro Market Regime (VIX Proxy)</label>
            <span className={`font-mono font-bold ${vix >= 20 ? 'text-red-400' : vix >= 10 ? 'text-orange-400' : 'text-emerald-400'}`}>
              {vix.toFixed(1)}
            </span>
          </div>
          <input
            type="range"
            min="5" max="40" step="0.5"
            value={vix}
            onChange={(e) => setVix(parseFloat(e.target.value))}
            className="w-full"
          />
          <div className="flex justify-between text-xs text-slate-500 mt-1">
            <span>Calm (5)</span>
            <span>Warning (20)</span>
            <span>Panic (40)</span>
          </div>
        </div>

        <button
          onClick={handleAnalyze}
          disabled={isLoading || !newsText}
          className="w-full py-3 bg-emerald-600 hover:bg-emerald-500 disabled:bg-slate-800 disabled:text-slate-500 text-white font-bold rounded-xl shadow-[0_0_15px_rgba(16,185,129,0.3)] transition-all flex items-center justify-center gap-2"
        >
          {isLoading ? <span className="animate-spin">🌀</span> : <Play size={18} />}
          {isLoading ? 'Executing Agents...' : 'Engage Pipeline'}
        </button>
      </div>

      {/* Pipeline Visualization */}
      <div className="flex-grow flex flex-col justify-center mt-4 border-t border-slate-800 pt-6 relative">
        {/* Nodes */}
        <div className="flex justify-between items-center relative z-10">
          {/* Agent 1 */}
          <div className={`flex flex-col items-center gap-2 w-1/3 ${isLoading ? 'opacity-50' : ''}`}>
            <div className={`w-12 h-12 rounded-full flex items-center justify-center border-2 bg-slate-900 
              ${result ? 'border-emerald-500 text-emerald-400' : 'border-slate-700 text-slate-500'}
              ${isLoading ? 'agent-node-active' : ''}
            `}>
              <Cpu size={20} />
            </div>
            <div className="text-center">
              <div className="text-xs font-bold text-slate-300">NLP Sentinel</div>
              {result && (
                <div className="text-[10px] text-emerald-400 font-mono mt-1">Score: {result.impact_score.toFixed(2)}</div>
              )}
            </div>
          </div>

          <ArrowRight className={`text-slate-700 ${result ? 'text-emerald-900' : ''}`} size={20} />

          {/* Agent 2 */}
          <div className={`flex flex-col items-center gap-2 w-1/3 ${isLoading ? 'opacity-50' : ''}`}>
            <div className={`w-12 h-12 rounded-full flex items-center justify-center border-2 bg-slate-900 
              ${result && result.is_material ? 'border-emerald-500 text-emerald-400' : 'border-slate-700 text-slate-500'}
            `}>
              <Database size={20} />
            </div>
            <div className="text-center">
              <div className="text-xs font-bold text-slate-300">Analog Analyst</div>
              {result && result.is_material && (
                <div className="text-[10px] text-emerald-400 font-mono mt-1">Sig: {result.raw_signal}</div>
              )}
            </div>
          </div>

          <ArrowRight className={`text-slate-700 ${result ? 'text-emerald-900' : ''}`} size={20} />

          {/* Agent 3 */}
          <div className={`flex flex-col items-center gap-2 w-1/3 ${isLoading ? 'opacity-50' : ''}`}>
            <div className={`w-12 h-12 rounded-full flex items-center justify-center border-2 bg-slate-900 
              ${result ? (result.final_position === 0 && result.raw_signal < 0 ? 'border-red-500 text-red-500' : 'border-emerald-500 text-emerald-400') : 'border-slate-700 text-slate-500'}
            `}>
              <ShieldAlert size={20} />
            </div>
            <div className="text-center">
              <div className="text-xs font-bold text-slate-300">Risk Gatekeeper</div>
              {result && (
                <div className={`text-[10px] font-mono mt-1 ${result.final_position === 0 ? 'text-red-400' : 'text-emerald-400'}`}>
                  Pos: {result.final_position}
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Final Result Panel */}
        {result && (
          <div className={`mt-8 p-4 rounded-xl border animate-slide-up flex items-start gap-3
            ${result.final_position === 0 && result.raw_signal < 0 ? 'bg-red-950/30 border-red-900/50 text-red-200' : 
              result.final_position < 0 ? 'bg-emerald-950/30 border-emerald-900/50 text-emerald-200' : 
              'bg-slate-800/50 border-slate-700 text-slate-300'}
          `}>
            <div className="mt-0.5">
              {result.final_position === 0 && result.raw_signal < 0 ? <XCircle className="text-red-500" size={18}/> : 
               result.final_position < 0 ? <CheckCircle className="text-emerald-500" size={18}/> : 
               <ShieldAlert className="text-slate-500" size={18}/>}
            </div>
            <div>
              <div className="text-sm font-bold mb-1">Pipeline Resolution</div>
              <div className="text-xs opacity-90 font-mono leading-relaxed">{result.decision_summary}</div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
