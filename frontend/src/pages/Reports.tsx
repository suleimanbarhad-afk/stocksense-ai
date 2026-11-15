import { useEffect, useState } from 'react';
import { Card } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Table } from '../components/ui/Table';
import { listExperiments, listBacktests } from '../api/endpoints';
import type { Experiment, BacktestSummary } from '../types';
import { Download } from 'lucide-react';

export function Reports() {
  const [experiments, setExperiments] = useState<Experiment[]>([]);
  const [backtests, setBacktests] = useState<BacktestSummary[]>([]);

  useEffect(() => {
    Promise.all([listExperiments(), listBacktests()]).then(([e, b]) => { setExperiments(e); setBacktests(b); }).catch(console.error);
  }, []);

  const download = (data: any, name: string) => {
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url; a.download = name; a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="p-6 space-y-6">
      <Card title="Experiments" subtitle="Download training run JSON">
        <Table
          columns={[
            { key: 'symbol', header: 'Symbol', render: (e: Experiment) => <span className="text-white">{e.symbol}</span> },
            { key: 'model', header: 'Model', render: (e) => e.model_type },
            { key: 'action', header: '', render: (e) => (
              <Button size="sm" variant="secondary" onClick={() => download(e, `exp_${e.id}.json`)}>
                <Download className="w-3 h-3 mr-1" />Export
              </Button>
            ), align: 'right' as const },
          ]}
          rows={experiments}
          emptyMessage="No experiments."
        />
      </Card>
      <Card title="Backtests" subtitle="Download backtest JSON">
        <Table
          columns={[
            { key: 'symbol', header: 'Symbol', render: (b: BacktestSummary) => <span className="text-white">{b.symbol}</span> },
            { key: 'model', header: 'Model', render: (b) => b.model_type },
            { key: 'action', header: '', render: (b) => (
              <Button size="sm" variant="secondary" onClick={() => download(b, `bt_${b.id}.json`)}>
                <Download className="w-3 h-3 mr-1" />Export
              </Button>
            ), align: 'right' as const },
          ]}
          rows={backtests}
          emptyMessage="No backtests."
        />
      </Card>
    </div>
  );
}
