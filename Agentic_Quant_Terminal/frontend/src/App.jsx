import { useState, useEffect } from 'react'
import { Terminal, Database } from 'lucide-react'
import AgentPipeline from './components/AgentPipeline'
import MetricsGrid from './components/MetricsGrid'

function App() {
  const [lastUpdated, setLastUpdated] = useState(new Date().toLocaleTimeString());

  // Real-time ticking clock simulation
  useEffect(() => {
    const timer = setInterval(() => {
      setLastUpdated(new Date().toLocaleTimeString());
    }, 1000);
    return () => clearInterval(timer);
  }, []);

  return (
    <div className="min-h-screen p-6 md:p-8 max-w-7xl mx-auto">

      {/* Header */}
      <header className="flex flex-col md:flex-row justify-between items-start md:items-center mb-10 gap-4 border-b border-slate-800 pb-6">
        <div>
          <h1 className="text-4xl font-black tracking-tight text-white mb-2 flex items-center">
            <Terminal className="mr-3 text-emerald-500" size={36} />
            <span className="shimmer-text">Agentic Quant Console</span>
          </h1>
          <p className="text-slate-400 font-mono text-sm tracking-wide">
            Multi-Agent ESG Sentiment Integration & Arbitrage System
          </p>
        </div>

        <div className="flex gap-4 font-mono">
          <div className="glass-panel-pro px-5 py-2.5 flex items-center text-sm border-emerald-900/50 text-emerald-400">
            <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse mr-3 shadow-[0_0_10px_#10b981]"></span>
            SYSTEM ONLINE
          </div>
          <div className="glass-panel-pro px-5 py-2.5 flex items-center text-sm text-slate-300">
            {lastUpdated}
          </div>
        </div>
      </header>

      {/* Main Grid Layout */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">

        {/* Left Column: Interactive Agent Pipeline */}
        <div className="lg:col-span-7 flex flex-col h-[600px]">
          <AgentPipeline />
        </div>

        {/* Right Column: Engine Metrics */}
        <div className="lg:col-span-5 flex flex-col gap-6 h-[600px]">
          <div className="glass-panel-pro p-6 h-full flex flex-col animate-slide-up" style={{ animationDelay: '0.1s' }}>
            <div className="flex justify-between items-center mb-6 border-b border-slate-800 pb-4">
              <h2 className="text-xl font-bold flex items-center text-emerald-400">
                <Database className="mr-2" size={24} />
                Backtest Engine Core
              </h2>
            </div>
            
            <MetricsGrid />
          </div>
        </div>

      </div>
    </div>
  )
}

export default App
