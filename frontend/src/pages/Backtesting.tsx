import { useEffect, useState } from 'react';
import { Card } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Table } from '../components/ui/Table';
import { EquityCurve } from '../components/charts/EquityCurve';
import { useToast } from '../components/ui/Toast';
import { listBacktests, listModels, runBacktest } from '../api/endpoints';
import type { BacktestSummary, BacktestDetail } from '../types';

export function Backtesting() {
  const [models, setModels] = useState<string[]>([]);
  const [backtests, setBacktests] = useState<BacktestSummary[]>([]);
  const [selected, setSelected] = useState<BacktestDetail | null>(null);
  const [running, setRunning] = useState(false);
  const [symbol, setSymbol] = useState('AAPL');
  const [modelType, setModelType] = useState('lstm');
  const { toast } = useToast();

  const refresh = () => listBacktests().then(setBacktests).catch(console.error);

  useEffect(() => {
    Promise.all([listModels(), listBacktests()]).then(([m, b]) => { setModels(m); setBacktests(b); }).catch(console.error);
  }, []);

  const handleRun = async () => {
    setRunning(true);
    try {
      const result = await runBacktest({ symbol: symbol.toUpperCase(), model_type: modelType, horizon: 1, threshold: 0.001 });
      toast('success', `Backtest done: ${result.total_return_pct.toFixed(2)}%`);
      setSelected(result);
      await refresh();
    } catch (e: any) {
      toast('error', e.message || 'Backtest failed');
    } finally { setRunning(false); }
  };

  return (
    <div className="p-6 space-y-6">
      <Card title="Run Backtest" subtitle="Simulate trading">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
          <input value={symbol} onChange={(e) => setSymbol(e.target.value.toUpperCase())}
            className="px-4 py-2 bg-background-dark border border-border-dark rounded-lg text-white" />
          <select value={modelType} onChange={(e) => setModelType(e.target.value)}
            className="px-4 py-2 bg-background-dark border border-border-dark rounded-lg text-white">
            {models.map((m) => <option key={m} value={m}>{m}</option>)}
          </select>
          <Button onClick={handleRun} loading={running}>Run Backtest</Button>
        </div>
      </Card>

      {selected && (
        <Card title={`${selected.symbol} — ${selected.strategy_name}`}>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-4">
            <div><div className="text-xs text-text-muted uppercase">Return</div>
              <div className={`text-2xl font-bold ${selected.total_return_pct > 0 ? 'text-success' : 'text-danger'}`}>
                {selected.total_return_pct.toFixed(2)}%
              </div>
            </div>
            <div><div className="text-xs text-text-muted uppercase">Sharpe</div>
              <div className="text-2xl font-bold text-white">{selected.sharpe_ratio.toFixed(2)}</div>
            </div>
            <div><div className="text-xs text-text-muted uppercase">Max DD</div>
              <div className="text-2xl font-bold text-danger">{selected.max_drawdown_pct.toFixed(2)}%</div>
            </div>
            <div><div className="text-xs text-text-muted uppercase">Excess</div>
              <div className={`text-2xl font-bold ${selected.excess_return_pct > 0 ? 'text-success' : 'text-danger'}`}>
                {selected.excess_return_pct.toFixed(2)}%
              </div>
            </div>
          </div>
          <EquityCurve data={selected.equity_curve} initialCapital={selected.initial_capital} height={350} />
        </Card>
      )}

      <Card title="Past Backtests">
        <Table
          columns={[
            { key: 'symbol', header: 'Symbol', render: (b: BacktestSummary) => <span className="text-white">{b.symbol}</span> },
            { key: 'model', header: 'Model', render: (b) => b.model_type },
            { key: 'return', header: 'Return', render: (b) => `${b.total_return_pct.toFixed(2)}%`, align: 'right' as const },
            { key: 'sharpe', header: 'Sharpe', render: (b) => b.sharpe_ratio.toFixed(2), align: 'right' as const },
          ]}
          rows={backtests}
          emptyMessage="No backtests yet."
        />
      </Card>
    </div>
  );
}
