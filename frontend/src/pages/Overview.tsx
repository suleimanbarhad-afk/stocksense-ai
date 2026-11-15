import { useEffect, useState } from 'react';
import { Card } from '../components/ui/Card';
import { StatCard } from '../components/ui/StatCard';
import { Badge } from '../components/ui/Badge';
import { Spinner } from '../components/ui/Spinner';
import { EmptyState } from '../components/ui/EmptyState';
import { listStocks, listExperiments, listBacktests } from '../api/endpoints';
import type { Stock, Experiment, BacktestSummary } from '../types';
import { TrendingUp, FlaskConical, BarChart3, Database } from 'lucide-react';
import { Link } from 'react-router-dom';

export function Overview() {
  const [stocks, setStocks] = useState<Stock[]>([]);
  const [experiments, setExperiments] = useState<Experiment[]>([]);
  const [backtests, setBacktests] = useState<BacktestSummary[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([listStocks(), listExperiments(), listBacktests()])
      .then(([s, e, b]) => { setStocks(s); setExperiments(e); setBacktests(b); })
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="p-8 flex justify-center"><Spinner size="lg" /></div>;

  return (
    <div className="p-6 space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <StatCard label="Stocks Tracked" value={stocks.length} icon={<Database className="w-5 h-5" />} />
        <StatCard label="Experiments" value={experiments.length} icon={<FlaskConical className="w-5 h-5" />} />
        <StatCard label="Backtests" value={backtests.length} icon={<BarChart3 className="w-5 h-5" />} />
        <StatCard label="Active Symbols" value={stocks.length} icon={<TrendingUp className="w-5 h-5" />} />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card title="Recent Experiments" subtitle="Latest model training runs" action={<Link to="/models" className="text-xs text-primary hover:underline">View all →</Link>}>
          {experiments.length === 0 ? (
            <EmptyState title="No experiments yet" description="Train a model to see results here" />
          ) : (
            <div className="space-y-3">
              {experiments.slice(0, 5).map((exp) => (
                <div key={exp.id} className="flex items-center justify-between p-3 bg-background-dark rounded-lg">
                  <div>
                    <div className="text-sm text-white font-medium">{exp.symbol} · {exp.model_type}</div>
                    <div className="text-xs text-text-muted">horizon {exp.horizon}d</div>
                  </div>
                  <div className="text-right">
                    <Badge variant={exp.metrics.r2 > 0 ? 'success' : 'danger'}>
                      R² {exp.metrics.r2.toFixed(3)}
                    </Badge>
                  </div>
                </div>
              ))}
            </div>
          )}
        </Card>

        <Card title="Recent Backtests" subtitle="Strategy performance vs buy-and-hold">
          {backtests.length === 0 ? (
            <EmptyState title="No backtests yet" description="Run a backtest to see results here" />
          ) : (
            <div className="space-y-3">
              {backtests.slice(0, 5).map((bt) => (
                <div key={bt.id} className="flex items-center justify-between p-3 bg-background-dark rounded-lg">
                  <div>
                    <div className="text-sm text-white font-medium">{bt.symbol} · {bt.model_type}</div>
                    <div className="text-xs text-text-muted">{bt.num_trades} trades</div>
                  </div>
                  <div className="text-right">
                    <Badge variant={bt.excess_return_pct > 0 ? 'success' : 'danger'}>
                      {bt.excess_return_pct > 0 ? '+' : ''}{bt.excess_return_pct.toFixed(2)}% vs benchmark
                    </Badge>
                  </div>
                </div>
              ))}
            </div>
          )}
        </Card>
      </div>
    </div>
  );
}