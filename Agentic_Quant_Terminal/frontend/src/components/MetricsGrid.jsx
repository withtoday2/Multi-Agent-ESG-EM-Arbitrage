import { useState, useEffect } from 'react';
import { Activity, Shield, Target, TrendingUp } from 'lucide-react';

export default function MetricsGrid() {
  const [metrics, setMetrics] = useState(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const fetchMetrics = async () => {
      try {
        const response = await fetch('/api/v1/backtest-metrics');
        const data = await response.json();
        setMetrics(data);
        setIsLoading(false);
      } catch (error) {
        console.error("Failed to fetch metrics", error);
        setIsLoading(false);
      }
    };
    fetchMetrics();
  }, []);

  if (isLoading) {
    return (
      <div className="flex-grow flex items-center justify-center bg-slate-900/20 rounded-xl border border-slate-700/50">
        <div className="animate-pulse flex flex-col items-center">
          <div className="w-12 h-12 border-4 border-emerald-500/30 border-t-emerald-500 rounded-full animate-spin mb-4"></div>
          <div className="text-emerald-500/50 font-mono text-sm">LOADING BACKTEST ENGINE...</div>
        </div>
      </div>
    );
  }

  if (!metrics) return null;

  return (
    <div className="flex-grow flex flex-col gap-4">
      <div className="p-4 bg-slate-900/40 rounded-xl border border-slate-700/50 text-sm text-slate-300 font-mono leading-relaxed">
        {metrics.description}
      </div>

      <div className="grid grid-cols-2 gap-4 flex-grow">
        {/* Metric Card 1 */}
        <div className="glass-panel-pro p-6 flex flex-col justify-center items-center relative overflow-hidden group">
          <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-emerald-600 to-emerald-400"></div>
          <Activity className="text-emerald-500 mb-3 group-hover:scale-110 transition-transform" size={32} />
          <div className="text-3xl font-black text-white font-mono">{metrics.sharpe_ratio.toFixed(2)}</div>
          <div className="text-xs text-slate-400 font-bold uppercase tracking-widest mt-1">Sharpe Ratio</div>
        </div>

        {/* Metric Card 2 */}
        <div className="glass-panel-pro p-6 flex flex-col justify-center items-center relative overflow-hidden group">
          <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-emerald-600 to-emerald-400"></div>
          <Shield className="text-emerald-500 mb-3 group-hover:scale-110 transition-transform" size={32} />
          <div className="text-3xl font-black text-white font-mono">{metrics.max_drawdown_percent}%</div>
          <div className="text-xs text-slate-400 font-bold uppercase tracking-widest mt-1">Max Drawdown</div>
        </div>

        {/* Metric Card 3 */}
        <div className="glass-panel-pro p-6 flex flex-col justify-center items-center relative overflow-hidden group">
          <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-emerald-600 to-emerald-400"></div>
          <Target className="text-emerald-500 mb-3 group-hover:scale-110 transition-transform" size={32} />
          <div className="text-3xl font-black text-white font-mono">{metrics.optimal_vix_threshold}</div>
          <div className="text-xs text-slate-400 font-bold uppercase tracking-widest mt-1">Optimal VIX Threshold</div>
        </div>

        {/* Metric Card 4 */}
        <div className="glass-panel-pro p-6 flex flex-col justify-center items-center relative overflow-hidden group">
          <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-emerald-600 to-emerald-400"></div>
          <TrendingUp className="text-emerald-500 mb-3 group-hover:scale-110 transition-transform" size={32} />
          <div className="text-3xl font-black text-white font-mono">{metrics.information_ratio}</div>
          <div className="text-xs text-slate-400 font-bold uppercase tracking-widest mt-1">Information Ratio</div>
        </div>
      </div>
    </div>
  );
}
